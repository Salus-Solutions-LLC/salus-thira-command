import unittest
from tools.private_manifest_console import completion_markers, safe_diagnostic_markers, EXPECTED

class ConsoleTests(unittest.TestCase):
    def valid(self):
        return '\n'.join(['prefix PRIVATE_MANIFEST_'+key+'='+value for key,value in EXPECTED.items()]+[
            'PRIVATE_MANIFEST_ENCRYPTED_SHA256='+'a'*64,
            'PRIVATE_MANIFEST_ENCRYPTED_BYTES=1234'])
    def test_repeated_progress_steps_do_not_conflict(self):
        text='PRIVATE_MANIFEST_STEP=initial_controls\nPRIVATE_MANIFEST_STEP=final_controls\n'+self.valid()
        self.assertEqual(len(completion_markers(text)),8)
    def test_conflicting_completion_values_fail(self):
        with self.assertRaisesRegex(ValueError,'CONFLICTING_COMPLETION_MARKERS'):
            completion_markers(self.valid()+'\nPRIVATE_MANIFEST_COMPLETE=0')
    def test_progress_alone_is_not_success(self):
        with self.assertRaisesRegex(ValueError,'MANIFEST_COMPLETION_UNVERIFIED'):
            completion_markers('PRIVATE_MANIFEST_STEP=private_retention')
    def test_invalid_hash_fails(self):
        with self.assertRaisesRegex(ValueError,'ENCRYPTED_DIGEST_UNVERIFIED'):
            completion_markers(self.valid().replace('a'*64,'private_text'))
    def test_invalid_size_fails(self):
        for value in ['0','3200001','-1','private_text']:
            with self.subTest(value=value),self.assertRaisesRegex(ValueError,'ENCRYPTED_SIZE_UNVERIFIED'):
                completion_markers(self.valid().replace('BYTES=1234','BYTES='+value))
    def test_noncompletion_and_raw_text_not_returned(self):
        rows=completion_markers(self.valid()+'\nPRIVATE_MANIFEST_FAILURE_CODE=UNCLASSIFIED\nPRIVATE_MANIFEST_SOURCE_TITLE=private_text\nraw confidential content')
        self.assertFalse(any('private' in value.lower() for value in rows.values()))
        self.assertNotIn('PRIVATE_MANIFEST_FAILURE_CODE',rows)
    def test_allowlisted_failure_is_visible_without_success_claim(self):
        text='PRIVATE_MANIFEST_STEP=initial_controls\nPRIVATE_MANIFEST_STEP=consideration_search\nPRIVATE_MANIFEST_FAILURE_STAGE=source_consideration\nPRIVATE_MANIFEST_FAILURE_CODE=SOURCE_ID_INVALID'
        self.assertEqual(safe_diagnostic_markers(text),{
            'PRIVATE_MANIFEST_LAST_STEP':'consideration_search',
            'PRIVATE_MANIFEST_FAILURE_STAGE':'source_consideration',
            'PRIVATE_MANIFEST_FAILURE_CODE':'SOURCE_ID_INVALID'})
        with self.assertRaisesRegex(ValueError,'MANIFEST_COMPLETION_UNVERIFIED'):
            completion_markers(text)
    def test_unknown_diagnostic_text_is_never_echoed(self):
        text='PRIVATE_MANIFEST_STEP=private_title\nPRIVATE_MANIFEST_FAILURE_CODE=private_title\nPRIVATE_MANIFEST_FAILURE_STAGE=private_title\nPRIVATE_MANIFEST_FAILURE_TYPE=private_title'
        self.assertEqual(safe_diagnostic_markers(text),{})
    def test_only_final_known_step_is_retained(self):
        self.assertEqual(safe_diagnostic_markers('PRIVATE_MANIFEST_STEP=initial_metadata\nPRIVATE_MANIFEST_STEP=final_controls'),{'PRIVATE_MANIFEST_LAST_STEP':'final_controls'})

if __name__=='__main__':
    unittest.main()
