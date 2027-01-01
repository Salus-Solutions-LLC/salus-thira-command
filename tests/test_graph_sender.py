"""Fictional programs and mocked Microsoft Graph only."""
import unittest
import json
import os
import re
from cryptography.fernet import Fernet
from salcapa_sender_directory import Directory
from salcapa_mail_gateway import PreferenceGateway
from salcapa_preference_projection import approved_profiles, published_topics
from salcapa_programs import identity
from unittest.mock import Mock, patch
import httpx
from fastapi.testclient import TestClient
from salcapa_graph_sender import Assignment, GraphSender, NAMES
from salcapa_subscriptions import Options
try:
    from . import test_library_mail as fixtures
except ImportError:
    import test_library_mail as fixtures


class TestTransport(unittest.TestCase):
    def setUp(self):
        self.f = fixtures.TestProgramMail()
        self.addCleanup(self.f.doCleanups)
        self.f.setUp()
        self.directory = Mock()
        self.directory.matches.return_value = self.directory.allowed.return_value = True
        self.directory.consume_reservation.return_value = self.f.account
        self.directory.reserve.return_value = True
        self.directory.resolve.return_value = "user@example.test"
        self.auth = Mock(return_value=True)
        self.credential = self.enterContext(patch("salcapa_graph_sender.ManagedIdentityCredential"))
        self.credential.return_value.__enter__.return_value.get_token.return_value.token = "fictional"
        self.post = self.enterContext(patch("salcapa_graph_sender.httpx.Client.post"))
        self.post.return_value.status_code = 202

    def directory_store(self):
        return self.f.data

    def test_expiry_does_not_create_subscriber(self):
        now = [10]
        d = Directory(self.directory_store(),Fernet.generate_key(),os.urandom(32),lambda:now[0])
        addr = "trial@example.test"
        self.assertTrue(d.reserve("a",addr,"local"))
        ref=d.consume_reservation("a",addr)
        self.assertFalse(d.allowed("a",ref))
        self.assertTrue(d.matches("a",ref,addr))
        now[0] += 961
        self.assertFalse(d.matches("a",ref,addr))
        self.assertEqual(d.purge_expired(),1)

    def service(self, org):
        binding = Assignment(7, self.f.keys[org], org, "https://example.test/preferences/"+org,
                             "sender@example.test", "11111111-1111-1111-1111-111111111111", 4102444800)
        self.f.sender = GraphSender(binding, self.directory, self.auth)
        return self.f.service(org)

    def test_three_scoped_links(self):
        for org in NAMES:
            mail = self.service(org)
            sender = mail.sender
            self.assertTrue(sender.allow_request(mail.scope, "user@example.test", "fictional"))
            link = mail.entry+"#"+"a"*43
            self.assertEqual(sender.issue_private_link(mail.scope, "user@example.test", link), self.f.account)
            args, kw = self.post.call_args
            self.assertEqual(args, ("https://graph.microsoft.com/v1.0/users/sender%40example.test/sendMail",))
            msg = kw["json"]["message"]
            self.assertEqual(set(msg), {"subject","toRecipients","body"})
            self.assertEqual(msg["toRecipients"], [{"emailAddress":{"address":"user@example.test"}}])
            self.assertIn(NAMES[org], msg["subject"])
            self.assertIn(link, msg["body"]["content"])
            self.assertFalse(kw["json"]["saveToSentItems"])
            self.assertEqual(mail.store.change(self.f.account).kinds, [])
        self.assertEqual(self.post.call_count, 3)

    def gateway(self, lookup, board=None):
        bindings = [self.service(org).sender.binding for org in NAMES]
        return PreferenceGateway(bindings, lookup, self.f.data, self.f.catalog, self.auth,
                                 Fernet.generate_key(), os.urandom(32), board, "https://example.test/help")

    def test_projection_withdrawal_stops_saved_session(self):
        snapshot = approved_profiles(self.f.db, 7)
        fetch = Mock(return_value=snapshot)
        app = self.gateway(fetch)
        client = TestClient(app, base_url="https://example.test", headers={"origin":"https://example.test"})
        self.addCleanup(client.close)
        for org in NAMES:
            path = "/preferences/" + org
            def send(suffix, body, **kw):
                return client.request("POST", path + suffix, json=body, **kw)
            self.assertEqual(send("/link", {"email": org + "@example.test"}).status_code, 200)
            body = self.post.call_args.kwargs["json"]["message"]["body"]["content"]
            token = re.search(r"#([A-Za-z0-9_-]{43})", body)[1]
            verified = send("/verify", {"token": token})
            self.assertEqual(verified.status_code, 200)
            headers = {"x-library-proof":verified.json()["proof"]}
            options = {"revision":verified.json()["revision"], "kinds":["materials"], "topics":[org]}
            fetch.return_value = dict(snapshot, profiles={k:v for k,v in self.f.keys.items() if k != org})
            for suffix, data in [("/save", options), ("/link", {"email":"fictional@example.test"})]:
                denial = send(suffix, data, headers=headers)
                self.assertEqual(denial.status_code, 503)
                self.assertEqual(denial.headers["cache-control"], "no-store")
            fetch.return_value = snapshot
            saved = send("/save", options, headers=headers)
            self.assertEqual(saved.status_code, 200)
            self.assertEqual(saved.json()["topics"], [org])
            off = send("/save", {"revision":saved.json()["revision"]}, headers=headers)
            self.assertEqual(off.status_code, 200)
            self.assertEqual((off.json()["topics"], off.json()["kinds"]), ([], []))
        self.assertEqual(self.post.call_count, 3)

    def test_managed_gateway_pins_one_identity_before_keys(self):
        from salcapa_mail_store import MailDatabase
        bindings = [self.service(org).sender.binding for org in NAMES]
        lookup = Mock(return_value=approved_profiles(self.f.db, 7))
        loader = Mock(return_value=(Fernet.generate_key(), os.urandom(32)))
        versions = ("1"*32, "2"*32)
        projection = published_topics(lookup.return_value, self.f.catalog)
        allowed = Mock(return_value=False)

        def start():
            return PreferenceGateway.managed(
                bindings, lookup, projection, self.auth, None, "https://example.test/help",
                host="fixture.postgres.database.azure.com", verify_database=allowed,
                key_versions=versions, load_keys=loader,
            )

        with self.assertRaises(ValueError):
            start()
        allowed.return_value = True
        self.auth.return_value = False
        with self.assertRaises(ValueError):
            start()
        self.auth.return_value = True
        lookup.return_value = {}
        with self.assertRaises(ValueError):
            start()
        loader.assert_not_called()
        lookup.return_value = approved_profiles(self.f.db, 7)
        with patch.dict(projection, extra="unrelated"):
            with self.assertRaises(ValueError):
                start()
        loader.assert_not_called()
        with patch.object(PreferenceGateway, "__init__", return_value=None) as init:
            start()
            args = init.call_args.args
            self.assertIsInstance(args[2], MailDatabase)
            self.assertEqual(args[2].role, "salcapa-library-send")
            self.assertEqual(args[5:7], loader.return_value)
        loader.assert_called_once_with(bindings[0].client_id, versions)
        self.post.assert_not_called()

    def test_one_fictional_subscriber_three_independent_programs(self):
        # Replace the database transport only. Run the actual managed gateway,
        # directory, consent, deduplication and suppression code against fixtures.
        bindings = [self.service(org).sender.binding for org in NAMES]
        snapshot = approved_profiles(self.f.db, 7)
        keys = (Fernet.generate_key(), os.urandom(32))
        self.enterContext(patch("salcapa_mail_connection.subscription_database",
                                return_value=self.f.data))

        def start():
            return PreferenceGateway.managed(
                bindings, lambda: snapshot, published_topics(snapshot, self.f.catalog),
                self.auth, None, "https://example.test/help",
                host="fixture.postgres.database.azure.com", verify_database=Mock(return_value=True),
                key_versions=("1"*32, "2"*32), load_keys=Mock(return_value=keys),
            )

        def connect(app):
            client = TestClient(app, base_url="https://example.test",
                                headers={"origin": "https://example.test"})
            self.addCleanup(client.close)
            return client

        address = "fictional@example.test"
        app = start()
        client = connect(app)
        proofs, accounts = {}, {}

        def save(org, value, use):
            return client.request("POST", "/preferences/" + org + "/save", json=value,
                                  headers={"x-library-proof": proofs[use]})

        def claim(org, item):
            mail = app.programs[org]
            return mail.store.claim(accounts[org], item, ["materials"], [org], "weekly",
                                    approved=True, sender_allows=mail.sender.allows)

        for org, mail in app.programs.items():
            path = "/preferences/" + org
            response = client.request("POST", path + "/link", json={"email": address})
            self.assertEqual(response.status_code, 200)
            body = self.post.call_args.kwargs["json"]["message"]["body"]["content"]
            token = re.search(r"#([A-Za-z0-9_-]{43})", body)[1]
            account = app.directory.ref("account", mail.scope, address)
            accounts[org] = account
            self.assertFalse(app.directory.allowed(mail.scope, account))
            verified = client.request("POST", path + "/verify", json={"token": token})
            self.assertEqual(verified.status_code, 200)
            self.assertEqual(verified.json()["kinds"], [])
            proofs[org] = verified.json()["proof"]
            self.assertFalse(claim(org, "pre-consent"))
            options = {"kinds":["materials"], "topics":[org], "revision":0}
            self.assertEqual(save(org, options, org).status_code, 200)
            self.assertTrue(claim(org, "first"))
            self.assertFalse(claim(org, "first"))
        self.assertEqual(len(set(accounts.values())), 3)
        self.assertEqual(len(set(proofs.values())), 3)
        for org in NAMES:
            for other in set(NAMES) - {org}:
                self.assertEqual(save(org, {"revision":1}, other).status_code, 403)
        self.assertEqual(save("salus", {"revision":1}, "salus").status_code, 200)
        app.directory.suppress(app.programs["hftp"].scope, accounts["hftp"])
        app = start()
        self.assertFalse(claim("salus", "next"))
        self.assertFalse(claim("hftp", "next"))
        self.assertTrue(claim("infragard", "next"))
        self.assertFalse(claim("infragard", "first"))
        self.assertEqual(self.post.call_count, 3)

    def test_isolated_release_checks_consent_and_approval_at_dispatch(self):
        from salcapa_mail_release import deliver, publication_release, newsletter_release
        from salcapa_mail_transfer import private_lookup, publisher_reply
        from dataclasses import replace
        snapshot = approved_profiles(self.f.db, 7)
        app = self.gateway(lambda: snapshot)
        client = TestClient(app, base_url="https://example.test", headers={"origin": "https://example.test"})
        self.addCleanup(client.close)
        for i, org in enumerate(NAMES):
            path = "/preferences/" + org
            mail = app.programs[org]
            email = "fictional@example.test"
            account = app.directory.ref("account", mail.scope, email)
            self.assertEqual(client.request("POST", path+"/link", json={"email": email}).status_code, 200)
            text = self.post.call_args.kwargs["json"]["message"]["body"]["content"]
            token = re.search(r"#([A-Za-z0-9_-]{43})", text)[1]
            proof = client.request("POST", path+"/verify", json={"token":token}).json()["proof"]
            headers = {"x-library-proof": proof}
            def save(rev, **opts):
                response = client.request("POST", path+"/save", json=dict(opts, revision=rev), headers=headers)
                self.assertEqual(response.status_code, 200)
            scope, version = self.f.publish(org)
            auth = Mock(return_value=True)

            def lookup():
                return publication_release(self.f.db, snapshot, self.f.catalog, org, scope,
                                           version, ["alerts", "news"], "immediate", auth)

            release = lookup()
            read_item = lookup
            lookup = private_lookup(mail, release.item, lambda key: publisher_reply(key, read_item))
            self.assertEqual(release.edition, "")
            self.assertNotIn(email, repr(release))
            self.assertNotIn("Test", repr(release))
            calls = self.post.call_count
            self.assertEqual(deliver(app, org, account, lookup), "blocked")
            save(0, kinds=["alerts","news","newsletter"], topics=[org])
            other = next(k for k in NAMES if k != org)
            with self.assertRaises(ValueError):
                deliver(app, other, account, lookup)
            with self.assertRaises(ValueError):
                deliver(app, org, account, lambda: replace(release, topic=other))
            auth.side_effect = [True, False]
            self.assertEqual(deliver(app, org, account, lookup), "blocked")
            auth.side_effect = None
            def withdraw(*args):
                if auth.call_count == 2:
                    save(1)
                return True
            auth.reset_mock()
            auth.side_effect = withdraw
            self.assertEqual(deliver(app, org, account, lookup), "blocked")
            auth.side_effect = None
            self.assertEqual(self.post.call_count, calls)
            save(2, kinds=["news","newsletter"])
            self.assertEqual(deliver(app, org, account, lookup), "accepted")
            self.assertEqual(deliver(app, org, account, lookup), "blocked")
            msg = self.post.call_args.kwargs["json"]["message"]
            self.assertIn("?topic=" + org + "&org=" + org + "#salus-discovery", msg["body"]["content"])
            self.assertIn(mail.entry, msg["body"]["content"])
            self.assertEqual(msg["toRecipients"], [{"emailAddress":{"address":email}}])
            key = "edition" + str(i)
            row = dict(profile=mail.profile,title="Exercise update",category="Newsletter",
                       status="Approved",preference_ref=identity(7,mail.profile,mail.entry),
                       issue=dict(masthead=NAMES[org],preheader="A drill",credit="Test team",
                                  photo="https://example.test/photo",origin="https://example.test/credit",
                                  sections=[dict(heading="Exercise",body="Review the plan.")]))
            self.f.db.execute("INSERT INTO program_events VALUES(7,?,'idea',?,1,'test',?)",
                              (i+10,key,json.dumps(row)))
            self.f.db.commit()

            def edition():
                return newsletter_release(self.f.db, snapshot, org, key, i+10, auth)
            read_edition = edition
            edition = private_lookup(mail, read_edition().item, lambda tag: publisher_reply(tag, read_edition))
            auth.return_value = False
            self.assertEqual(deliver(app, org, account, edition), "blocked")
            auth.return_value = True
            self.assertEqual(deliver(app, org, account, edition), "accepted")
            self.assertEqual(deliver(app, org, account, edition), "blocked")
            msg = self.post.call_args.kwargs["json"]["message"]
            self.assertEqual(msg["bccRecipients"], [{"emailAddress":{"address":email}}])
            self.assertIn(mail.entry, msg["body"]["content"])
            self.assertEqual(self.post.call_count, calls+2)
        self.assertEqual(self.post.call_count,9)

    def test_organization_return_paths_and_shared_request_isolation(self):
        snapshot = approved_profiles(self.f.db, 7)
        board = "https://example.test/salus-request"
        app = self.gateway(lambda: snapshot, board)
        with TestClient(app, base_url="https://example.test", headers={"origin":"https://example.test"}) as client:
            for org, name in NAMES.items():
                path = "/preferences/" + org
                for suffix in ["", "/"]:
                    page = client.get(path + suffix, follow_redirects=False)
                    self.assertEqual(page.status_code, 200)
                    self.assertEqual(page.headers["referrer-policy"], "no-referrer")
                    self.assertIn("no-store", page.headers["cache-control"])
                    self.assertIn("discoverylibrary-old?org=" + org + "#salus-discovery", page.text)
                    self.assertIn("<h1>" + name + " email updates</h1>", page.text)
                    self.assertIn("expires in 15 minutes", page.text)
                    self.assertEqual(board in page.text, org == "salus")
                    self.assertEqual("<article hidden>" in page.text, org != "salus")
                    self.assertNotIn("reader@example.test", page.text)
                self.assertEqual(client.get(path+"//").status_code,404)
                self.assertEqual(client.get(path+"/?bad=1").status_code,404)
                self.assertEqual(client.request("POST", path+"/link/",json={}).status_code,404)
        self.post.assert_not_called()

    def test_combined_program_gateway(self):
        snapshot = approved_profiles(self.f.db, 7)
        app = self.gateway(lambda: snapshot)
        client=TestClient(app,base_url="https://example.test",headers={"origin":"https://example.test"})
        self.addCleanup(client.close)
        for org in NAMES:
            path="/preferences/"+org
            response=client.get(path)
            self.assertEqual(response.status_code,200)
            self.assertIn(NAMES[org],response.text)
            self.assertEqual(client.get(path+"?bad=1").status_code,404)
            self.assertEqual(client.get("https://other.test"+path).status_code,404)
            client.request("POST",path+"/link",json={"email":org+"@example.test"})
            body=self.post.call_args.kwargs["json"]["message"]["body"]["content"]
            token=re.search(r"#([A-Za-z0-9_-]{43})",body)[1]
            for other in NAMES:
                if other!=org:
                    wrong=client.request("POST","/preferences/"+other+"/verify",json={"token":token})
                    self.assertEqual(wrong.status_code,403)
            self.assertEqual(client.request("POST",path+"/verify",json={"token":token}).status_code,200)
        self.assertEqual(client.get("/send").status_code,404)
        self.auth.return_value=False
        self.assertEqual(client.get("/preferences/salus").status_code,503)

    def test_wrong_program_and_revocation(self):
        mail = self.service("salus")
        for link in ["https://example.test/preferences/hftp#"+"a"*43, mail.entry+"#a", mail.entry+"#"+"a"*43+"\r\n"]:
            with self.assertRaises(ValueError):
                mail.sender.issue_private_link(mail.scope, "user@example.test",link)
        self.auth.return_value = False
        self.assertFalse(mail.sender.allow_request(mail.scope, "user@example.test","host"))
        with self.assertRaises(ValueError):
            mail.sender.issue_private_link(mail.scope, "user@example.test",mail.entry+"#"+"a"*43)
        self.post.assert_not_called()

    def test_consent_duplicate_and_opt_out(self):
        for org in NAMES:
            mail = self.service(org)
            def deliver(step):
                if step not in published:
                    published[step] = self.f.publish(org,step)
                return mail.sender.publication(mail,self.f.db,self.f.account,*published[step],
                                               ["materials"],"weekly",lambda *a:True)
            published = {}
            self.assertEqual(deliver("intro"),"blocked")
            opts=mail.store.change(self.f.account, Options(kinds=["materials"], topics=[org]))
            self.assertEqual(deliver("intro"),"accepted")
            body = self.post.call_args.kwargs["json"]["message"]["body"]["content"]
            self.assertIn("?topic=" + org + "&org=" + org + "#salus-discovery", body)
            self.assertIn(mail.entry, body)
            self.assertEqual(deliver("intro"),"blocked")
            self.directory.allowed.return_value=False
            self.assertEqual(deliver("paper"),"blocked")
            self.directory.allowed.return_value=True
            mail.store.change(self.f.account,Options(revision=opts.revision))
            self.assertEqual(deliver("panel"),"blocked")
        self.assertEqual(self.post.call_count,3)

    def test_uncertain_result_has_no_retry(self):
        mail=self.service("salus")
        mail.store.change(self.f.account,Options(kinds=["news"]))
        args=(mail,self.f.db,self.f.account,*self.f.publish("salus"),["news"],"immediate",lambda *a:True)
        self.post.side_effect=httpx.ReadTimeout("uncertain")
        self.assertEqual(mail.sender.publication(*args),"unknown")
        self.assertEqual(mail.sender.publication(*args),"blocked")
        self.post.assert_called_once()

    def test_portals_to_one_blind_copy_each(self):
        path = self.directory_store()
        self.directory = Directory(path,Fernet.generate_key(),os.urandom(32))
        accounts = set()
        for i, org in enumerate(NAMES):
            service = self.service(org)
            app = service.portal(None,"https://example.test/help",self.f.connect)
            client = TestClient(app,base_url="https://example.test",headers={"origin":"https://example.test"})
            self.addCleanup(client.close)
            def send(action,data):
                return client.request("POST","/preferences/"+org+"/"+action,json=data)
            email="subscriber@example.test"
            self.assertEqual(send("link",{"email":email}).json(),{"requested":True})
            txt=self.post.call_args.kwargs["json"]["message"]["body"]["content"]
            token = re.search(r"#([A-Za-z0-9_-]{43})",txt)[1]
            if i:
                self.assertEqual(send("verify",{"token":previous}).status_code,403)
            previous = token
            opts = send("verify",{"token":token}).json()
            self.assertEqual(send("verify",{"token":token}).status_code,403)
            client.headers["x-library-proof"]=opts["proof"]
            self.assertEqual(send("save",{"kinds":["newsletter"]}).status_code,200)
            account=self.directory.ref("account",service.scope,email)
            accounts.add(account)
            self.assertEqual(self.directory.resolve(service.scope,account),email)
            row=dict(profile=service.profile,title="Exercise update",category="Newsletter",
                     status="Approved", preference_ref=identity(7,service.profile,service.entry),
                     issue=dict(masthead=NAMES[org],preheader="A fictional drill",credit="Test team",
                                photo="https://example.test/photo",origin="https://example.test/credit",
                                sections=[dict(heading="Exercise",body="Review the plan.")]))
            key="edition"+str(i)
            self.f.db.execute("INSERT INTO program_events VALUES(7,?,'idea',?,1,'test',?)",
                              (i+10,key,json.dumps(row)))
            self.f.db.commit()
            args=(service,self.f.db,account,key,i+10,lambda *args:True)
            self.assertEqual(service.sender.newsletter(*args),"accepted")
            msg=self.post.call_args.kwargs["json"]["message"]
            self.assertIn(service.entry,msg["body"]["content"])
            self.assertNotIn("toRecipients",msg)
            self.assertEqual(msg["bccRecipients"],[{"emailAddress":{"address":email}}])
            self.assertEqual(service.sender.newsletter(*args),"blocked")
            self.assertEqual(send("save",{"revision":1,"kinds":[]}).status_code,200)
            self.assertFalse(service.store.change(account).kinds)
            self.directory.suppress(service.scope,account)
            self.assertFalse(self.directory.allowed(service.scope,account))
        self.assertEqual(self.post.call_count,6)
        self.assertEqual(len(accounts),3)
        if hasattr(path,"read_bytes"):
            self.assertNotIn(email.encode(),path.read_bytes())
        self.assertFalse(self.directory.reserve(service.scope,email,"testclient"))
