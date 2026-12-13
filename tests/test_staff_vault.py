import os
import unittest
from unittest.mock import patch

import salus_research
import salus_staff_assistant
import secret_provider


class StaffVaultTest(unittest.TestCase):
    def setUp(self):
        self.ctx = {"tenant_id": 71, "user_id": 22}
        cfg = {"SALUS_SECRET_BACKEND": "azure_keyvault",
               "SALUS_STAFF_ASSISTANT_ENABLED": "1",
               "SALUS_STAFF_ASSISTANT_71_22": "1",
               "SALUS_STAFF_OPENAI_MODEL": "fixture",
               "SALUS_STAFF_AI_DAILY_REQUESTS": "3",
               "SALUS_STAFF_CHAT_VAULT_ENABLED": "1"}
        settings = patch.dict(os.environ, cfg, clear=True)
        settings.start()
        self.addCleanup(settings.stop)
        provider = patch.object(secret_provider, "secret")
        self.read = provider.start()
        self.addCleanup(provider.stop)

    def test_vault(self):
        self.read.return_value = "fixture"
        self.assertEqual(salus_staff_assistant.configuration(self.ctx), ("fixture", "fixture", 3))
        self.read.assert_called_once_with("SALUS_STAFF_OPENAI_KEY")
        self.assertIsNone(salus_staff_assistant.configuration(dict(self.ctx, user_id=23)))
        with patch.dict(os.environ, {"SALUS_STAFF_OPENAI_KEY": "forbidden"}):
            self.assertIsNone(salus_staff_assistant.configuration(self.ctx))
        self.assertEqual(self.read.call_count, 1)

    def test_missing(self):
        self.read.side_effect = secret_provider.SecretProviderError("fixture")
        self.assertIsNone(salus_staff_assistant.configuration(self.ctx))
        self.assertEqual(salus_research.chat_links(self.ctx), {})

    def test_chat_scope(self):
        self.read.return_value = "00000000-0000-4000-8000-000000000001"
        links = salus_research.chat_links(self.ctx)
        self.assertEqual(set(links), {"ROLLOUT", "OSINT", "LIBRARY", "ADVON"})
        self.assertTrue(links["ADVON"].startswith("https://chatgpt.com/c/"))
        self.assertTrue(all(c.args[0].startswith("SALUS_STAFF_CHAT_71_22_")
                            for c in self.read.call_args_list))
        with patch.dict(os.environ, {"SALUS_STAFF_CHAT_71_22_ADVON_KEYVAULT_NAME": "other"}):
            self.assertNotIn("ADVON", salus_research.chat_links(self.ctx))
        self.read.return_value = "https://invalid.example"
        self.assertEqual(salus_research.chat_links(self.ctx), {})
