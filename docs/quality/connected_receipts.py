"""Exercise the v3.333 review ledger offline with fictional administrators and records.

Run with the Salus release dependencies from the root of the frozen v3.333
checkout. This tests a local ledger, never a delivery or a live permission.
"""
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT), str(ROOT / 'tests')]
import test_connected_review as fixture
from test_discovery_manager import HEADERS
from salcapa_connected_review import DEST


class ReviewReceipts(unittest.TestCase):
    def setUp(self):
        self.case = fixture.ConnectedReview()
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()
        self.case.qualify()
        self.first = self.case.view()['history'][0]
        self.assertEqual(datetime.fromisoformat(self.first['due']) -
                         datetime.fromisoformat(self.first['at']), timedelta(hours=24))
        self.assertEqual(set(DEST), {'Discovery Library', 'Flywheel', 'Knowledge Library', 'OSINT Library'})

    def verify(self, expected, queued=True):
        result = self.case.view()
        self.assertEqual(result['confirmed'], list(expected))
        self.assertEqual(result['history'][0]['due'], self.first['due'])
        self.assertEqual(self.case.base['key'] in {row['key'] for row in result['queue']}, queued)
        return result

    def receipt(self, dest, code=200):
        return self.case.send('confirm', code, destination=dest, evidence='Fictional destination readback')

    def test_eight_receipts_recovery_and_return(self):
        t = self.case
        self.verify([])
        for index, dest in enumerate(DEST):
            with self.subTest(stage='qualification', destination=dest):
                t.core.fail = True
                self.receipt(dest, 500)
                t.core.fail = False
                self.verify(DEST[:index])
                self.receipt(dest)
                self.receipt(dest, 409)
                self.verify(DEST[:index+1])
        t.send('exercise', before=91, after=63, evidence='Fictional drill recorded', decision='Retest under different conditions')
        self.verify([])
        for index, dest in enumerate(reversed(DEST)):
            with self.subTest(stage='return', destination=dest):
                t.core.fail = True
                self.receipt(dest, 500)
                t.core.fail = False
                self.verify(DEST[::-1][:index])
                self.receipt(dest)
                self.receipt(dest, 409)
                self.verify(DEST[::-1][:index+1], index+1 < len(DEST))
        result = self.verify(DEST[::-1], False)
        self.assertEqual(sum(e['action']=='confirm' for e in result['history']), 8)
        r = t.client.post('/api/admin/discovery', headers=HEADERS, json=dict(
            key=t.base['key'], revision=1, action='save', content=dict(t.data, summary='Fictional revision')))
        self.assertEqual(r.status_code, 200)
        t.base['revision'] = 2
        result = self.verify([])
        self.assertEqual(result['returned'], '91 s to 63 s')
        self.assertEqual(result['stage'], 'revision changed')
        self.assertNotIn('call tree', str(result))

    def test_permission_rechecked_between_receipts(self):
        t = self.case
        self.receipt(DEST[0])
        t.member = True
        self.receipt(DEST[1], 403)
        t.member = False
        self.verify(DEST[:1])
        t.core.ctx['tenant_id'] = 6
        self.receipt(DEST[1], 403)
        t.core.ctx['tenant_id'] = 5
        self.verify(DEST[:1])
        t.send('withdraw', evidence='Fictional permission withdrawn')
        self.receipt(DEST[1], 409)
        result = self.verify([])
        self.assertNotIn('reference', result)
        self.assertNotIn('source', result)
        self.assertNotIn('call tree', str(result))


if __name__ == '__main__':
    unittest.main()
