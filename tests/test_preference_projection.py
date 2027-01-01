import unittest
from unittest.mock import Mock
from salcapa_preference_projection import PreferenceProfiles, approved_profiles, published_topics, subscription_catalog
from salcapa_library_mail import ProgramMail, NAMES
try:
    from . import test_library_mail as fixtures
except ImportError:
    import test_library_mail as fixtures


class TestProjection(unittest.TestCase):
    def setUp(self):
        f = self.f = fixtures.TestProgramMail()
        self.addCleanup(f.doCleanups)
        f.setUp()
        self.snapshot = approved_profiles(f.db, 7)
        self.fetch = Mock(return_value=self.snapshot)
        self.source = PreferenceProfiles(7, f.keys, self.fetch)

    def mail(self, org):
        return ProgramMail(self.source, self.f.data, 7, org, self.f.keys[org], self.f.catalog, self.f.sender)


    def test_preference_catalog_excludes_nonpublic_and_unassigned_topics(self):
        source = dict(self.f.catalog)
        source["hidden"] = dict(source["salus"], key="hidden", status="draft")
        source["orphan"] = dict(source["hftp"], key="orphan", organization=None)
        source["salus"] = dict(source["salus"], board="omitted",
                               content={"title": "Salus", "private": "omitted"})
        data = published_topics(self.snapshot, source)
        self.assertEqual(data["topics"], {org: {org: title} for org, title in NAMES.items()})
        self.assertEqual(subscription_catalog(data, self.snapshot), self.f.catalog)
        source["salus"]["content"]["title"] = "changed"
        self.assertEqual(data["topics"]["salus"]["salus"], "Salus")

    def test_topic_projection_rejects_mixed_scope_and_extra_fields(self):
        data = published_topics(self.snapshot, self.f.catalog)
        for bad in [dict(data, tenant=8), dict(data, tenant=True), dict(data, secret="extra"),
                    dict(data, profiles=dict(self.f.keys, salus=self.f.keys["hftp"])),
                    dict(data, topics={"salus": {}}), self.f.catalog]:
            with self.assertRaises(ValueError):
                subscription_catalog(bad, self.snapshot)
        for bad in [{"hftp": "duplicate"}, {"a/b": "Wrong"}, {"test": {"title": "extra"}},
                    {"test": "New" + chr(10) + "line"}, {"test": "x" * 121}]:
            with self.assertRaises(ValueError):
                subscription_catalog(dict(data, topics=dict(data["topics"], salus=bad)), self.snapshot)

    def test_program_without_topics_never_inherits_another_program(self):
        data = published_topics(self.snapshot, {"salus": self.f.catalog["salus"]})
        self.assertEqual(data["topics"]["hftp"], {})
        self.assertEqual(data["topics"]["infragard"], {})
        self.assertEqual(list(subscription_catalog(data, self.snapshot)), ["salus"])

    def test_three_programs(self):
        self.assertEqual(self.snapshot, {"tenant":7, "profiles":self.f.keys})
        for org in NAMES:
            self.assertEqual(set(self.mail(org).store.topics), {org})
        self.assertEqual(self.fetch.call_count, 3)

    def test_block_extra_or_rebound_data(self):
        for bad in (dict(self.snapshot, notes="private"), dict(self.snapshot, tenant=8),
                    dict(self.snapshot, profiles=dict(self.f.keys, hftp=self.f.keys["salus"])), {}):
            self.fetch.return_value = bad
            with self.assertRaises(ValueError):
                self.mail("hftp")

    def test_no_discovery_or_program_history(self):
        with self.assertRaises(ValueError):
            self.source.execute("SELECT * FROM discovery_work WHERE tenant_id=? AND scope=?", (7,"x"))
        self.fetch.assert_not_called()
        self.source.close()
        with self.assertRaises(ValueError):
            self.mail("infragard")
