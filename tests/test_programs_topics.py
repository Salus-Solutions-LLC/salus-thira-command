"""Topic handoff and feedback. Synthetic profiles and public catalog only."""
from datetime import date
from email import policy
from email.parser import BytesParser
import unittest

from salcapa_newsletter import Article, Issue, render
from salcapa_programs import collect, lessons


class Topics(unittest.TestCase):
    def test_card_and_envelope(self):
        title, url, _ = next(iter(collect("Discovery")))
        self.assertIn("discoverylibrary-old?topic=", url)
        key = url.split("topic=")[1].split("#")[0]
        article = Article(heading="Field exercise", body="Try a handoff.", topic=key, link="https://example.org/map")
        issue = Issue(masthead="Local edition", preheader="Practice", photo="https://example.org/photo",
                      credit="Illustration", origin="https://example.org/credit", sections=[article])
        html, raw = render("Decision", issue, date(2026, 12, 22))
        msg = BytesParser(policy=policy.default).parsebytes(raw)
        for view in (html, msg.get_body(("plain",)).get_content()):
            self.assertIn(article.link, view)
            self.assertEqual(view.count(url), 1)
            self.assertNotIn("/group/", view)
        self.assertFalse(any(msg.get(h) for h in ("To", "Cc", "Bcc")))
        article.link = url
        self.assertEqual(render("Decision", issue, None)[0].count(url), 1)
        for value in ("private-draft", "https://example.org", "../files"):
            with self.assertRaises(ValueError):
                Article(heading=title, body="Sample", topic=value)

    def test_program_boundaries(self):
        p = dict(key="a", focus="training")
        rows = {i: dict(kind="idea", profile="a", status="Delivered", response="Useful",
                        title="Training", category="Newsletter", highlight="Question", revision=i,
                        issue={"sections": [{"heading":"Question", "topic":"salthira"}]}) for i in range(3)}
        self.assertEqual(lessons(p, rows)["topic"], "salthira")
        for key in ("b","c"):
            self.assertFalse(lessons(dict(p, key=key), rows)["topic"])
        self.assertFalse(lessons(dict(p, learn=False), rows)["topic"])
        rows[0]["status"]="Inbox"
        self.assertFalse(lessons(p, rows)["topic"])
        rows[0]["status"]="Delivered"
        rows[0]["issue"]["sections"] *= 2
        self.assertFalse(lessons(p, rows)["topic"])
