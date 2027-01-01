"""Public topic destinations and checked release receipts only. No email or HTTP."""
import unittest
from urllib.parse import parse_qs, urlsplit
from salcapa_library_mail import NAMES, check_topic_receipt, topic_destination


class TestDestination(unittest.TestCase):
    def test_each_link_has_its_own_return_view(self):
        for org in NAMES:
            with self.subTest(org=org):
                value = topic_destination(org, "readiness-2027")
                page = urlsplit(value)
                self.assertEqual((page.scheme, page.netloc, page.path, page.fragment),
                                 ("https", "www.salus.solutions", "/discovery-library", "salus-discovery"))
                self.assertEqual(parse_qs(page.query), {"topic":["readiness-2027"], "org":[org]})
                check_topic_receipt(value, org, "readiness-2027")

    def test_legacy_and_reordered_urls(self):
        for org in NAMES:
            for query in ["topic=ready", "topic=ready&org="+org, "org="+org+"&topic=ready"]:
                for tail in ("", "#salus-discovery"):
                    check_topic_receipt("https://www.salus.solutions/discoverylibrary-old?"+query+tail,
                                        org, "ready")

    def test_mismatch_or_extra_information_never_becomes_a_link(self):
        for org in NAMES:
            other = next(n for n in NAMES if n != org)
            wrong = ["?topic=ready&org="+other, "?topic=other&org="+org, "?topic=ready&topic=ready",
                     "?topic=ready&org=", "?topic=ready&", "?topic=ready&org="+org+"&org="+org,
                     "?topic=ready#private", "?topic=ready&account=fictional", "?topic=read\ny",
                     "?topic=ready&org=all", "/draft?topic=ready", "?topic=ready#unsub"]
            for path in ("/discoverylibrary-old", "/discovery-library"):
                for item in wrong:
                    with self.subTest(org=org, path=path, item=item), self.assertRaises(ValueError):
                        check_topic_receipt("https://www.salus.solutions"+path+item, org, "ready")
            link = topic_destination(org, "ready")
            for item in [link.replace("https:", "http:"), link.replace("www.", ""), None, link * 5]:
                with self.assertRaises(ValueError):
                    check_topic_receipt(item, org, "ready")

    def test_reject_unrecognized_targets(self):
        for arg in [["all","ready"],["","ready"],["hftp","not approved"],["salus","a"*81],
                    ["salus","ready?org=hftp"],["salus",None],["salus","ready#board"]]:
            with self.assertRaises(ValueError):
                topic_destination(*arg)
