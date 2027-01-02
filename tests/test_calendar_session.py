from unittest import TestCase
from unittest.mock import patch
import salcapa_calendar_session as s


class Grant(TestCase):
    def setUp(self):
        self.ctx=dict(tenant_id=1,user_id=2,auth_mode="oidc")
        self.claims={"oid":"person"}
        self.tokens=dict(scope="Calendars.ReadWrite",expires_in=3600,access_token="fictional",token_type="Bearer")
        pin=s.sha256(b"person").hexdigest()
        env=patch.dict(s.os.environ,{"SALUS_FLY_CALENDAR_PIN_1_2":pin})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(s._cache.clear)
        check=patch.object(s,"verify_calendar")
        self.check=check.start()
        self.addCleanup(check.stop)
        s.begin(self.ctx,"session","state")

    def finish(self):
        s.complete("state",self.claims,self.tokens)

    def test_signout_before_callback(self):
        s.discard("session")
        self.assertRaises(s.HTTPException,self.finish)
        self.check.assert_not_called()

    def test_signout_during_verification(self):
        self.check.side_effect=lambda *_:s.discard("session")
        self.assertRaises(s.HTTPException,self.finish)
        self.assertFalse(s.credential(self.ctx,"session"))

    def test_superseded_attempt(self):
        s.begin(self.ctx,"session","later")
        self.assertRaises(s.HTTPException,self.finish)
        s.complete("later",self.claims,self.tokens)
        self.assertEqual(s.credential(self.ctx,"session"),"fictional")

    def test_simultaneous_organizers(self):
        other=dict(self.ctx,user_id=3)
        with patch.dict(s.os.environ,{"SALUS_FLY_CALENDAR_PIN_1_3":s.sha256(b"second").hexdigest()}):
            s.begin(other,"other","next")
            self.finish()
            s.complete("next",{"oid":"second"},dict(self.tokens,access_token="second-token"))
            self.assertFalse(s.credential(other,"session"))
            self.assertFalse(s.credential(self.ctx,"other"))
            s.discard("session")
            self.assertEqual(s.credential(other,"other"),"second-token")

    def test_invalid_pin_never_uses_stored_credential(self):
        import salcapa_flywheel_episode as ep
        for org in ("SALUS","HFTP","INFRAGARD"):
            suffix="1_2_"+org
            settings={"SALUS_FLY_CALENDAR_PIN_1_2":"invalid",
                      "SALUS_FLY_ORGANIZER_"+suffix:"host@example.org"}
            with patch.dict(s.os.environ,settings),patch.object(ep,"protected",return_value=ep.base64.b64encode(bytes(32))) as read:
                self.assertIsNone(ep.settings(self.ctx,org)[2])
                read.assert_called_once_with("SALUS_FLY_INVITATION_KEY_"+suffix)

    def test_bound(self):
        self.finish()
        self.assertEqual(s.credential(self.ctx,"session"),"fictional")
        self.assertFalse(s.credential(self.ctx,"different"))
        self.assertFalse(s.credential(dict(self.ctx,user_id=3),"session"))
        self.assertFalse(s.credential(dict(self.ctx,tenant_id=2),"session"))
        s.discard("session")
        self.assertFalse(s.credential(self.ctx,"session"))

    def test_wrong_person(self):
        self.claims["oid"]="other"
        self.assertRaises(s.HTTPException,self.finish)

    def test_replay(self):
        self.finish()
        self.assertRaises(s.HTTPException,self.finish)

    def test_excess(self):
        self.tokens["scope"]+=" Mail.Send"
        self.assertRaises(s.HTTPException,self.finish)

    def test_no_permission(self):
        self.tokens["scope"]="openid"
        self.assertRaises(s.HTTPException,self.finish)

    def test_expiry(self):
        self.finish()
        with patch.object(s,"monotonic",return_value=s.monotonic()+3601):
            self.assertFalse(s.credential(self.ctx,"session"))

    def test_revoked(self):
        self.finish()
        with patch.dict(s.os.environ,{"SALUS_FLY_CALENDAR_PIN_1_2":""}):
            self.assertFalse(s.credential(self.ctx,"session"))

        self.assertFalse(s.credential(self.ctx,"session"))

    def test_changed_assignment_before_callback(self):
        self.claims["oid"]="new-person"
        with patch.dict(s.os.environ,{"SALUS_FLY_CALENDAR_PIN_1_2":s.sha256(b"new-person").hexdigest()}):
            self.assertRaises(s.HTTPException,self.finish)
            self.check.assert_not_called()

    def test_wrong_authentication_mode(self):
        self.finish()
        self.assertFalse(s.credential(dict(self.ctx,auth_mode="local"),"session"))

    def test_pending_timeout(self):
        with patch.object(s,"monotonic",return_value=s.monotonic()+301):
            self.assertRaises(s.HTTPException,self.finish)
            self.check.assert_not_called()

    def test_unauthorized(self):
        self.assertRaises(s.HTTPException,s.begin,dict(self.ctx,user_id=8),"other","new")

    def test_missing_provider(self):
        self.check.side_effect=s.HTTPException(403,"Unavailable")
        self.assertRaises(s.HTTPException,self.finish)
        self.assertFalse(s.credential(self.ctx,"session"))


class Provider(TestCase):
    def test_host_and_teams(self):
        owner="fictional@salus.solutions"
        settings={"SALUS_FLY_ORGANIZER_1_2_"+k:owner for k in ("SALUS","HFTP","INFRAGARD")}
        with patch.dict(s.os.environ,settings),patch("salcapa_flywheel_calendar.Outlook.request") as fetch:
            for who,edit,providers in [(owner,False,["teamsForBusiness"]),(owner,True,[]),("other@salus.solutions",True,["teamsForBusiness"])]:
                fetch.return_value={"owner":{"address":who},"canEdit":edit,"allowedOnlineMeetingProviders":providers}
                self.assertRaises(s.HTTPException,s.verify_calendar,"1_2","fictional")
            fetch.return_value={"owner":{"address":owner},"canEdit":True,"allowedOnlineMeetingProviders":["teamsForBusiness"]}
            s.verify_calendar("1_2","fictional")
            self.assertTrue(all(c.args==("GET","calendar") for c in fetch.call_args_list))
