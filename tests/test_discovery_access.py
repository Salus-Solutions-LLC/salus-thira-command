"""No real identities, network, invitations or membership changes."""
from unittest import TestCase
from unittest.mock import Mock, patch
import salcapa_board_requests as q


class LibraryCoverage(TestCase):
    def setUp(self):
        self.boards = {str(i):dict(id=str(i),slug="topic-"+str(i)) for i in range(17)}
        inventory = {k:{**v,"pendingMembersCount":0,"privacyStatus":"PRIVATE",
                        "accessRestriction":{"type":"ADMIN_APPROVAL"}} for k,v in self.boards.items()}
        self.inventory = inventory
        self.enterContext(patch.object(q,"inventory",return_value=inventory))
        self.current = self.enterContext(patch.object(q,"current",return_value={}))
        self.read = self.enterContext(patch.object(q,"library_memberships",return_value={}))
        self.wix = Mock()
        self.wix.post.return_value.status_code = 200

    def grant(self):
        return q.grant_topics(self.wix,"fictional",self.boards,Mock(),Mock())

    def test_single_request_checks_seventeen(self):
        self.read.side_effect=[{},dict.fromkeys(self.boards,"JOINED")]
        self.assertEqual(self.grant(),{"verified":17,"unconfirmed":[]})
        self.assertEqual(self.wix.post.call_count,17)
        for call in self.wix.post.call_args_list:
            self.assertEqual(call.kwargs["json"],{"memberIds":["fictional"]})

    def test_invitation_is_not_access(self):
        self.read.return_value={"0":"JOINED","1":"PENDING"}
        self.assertEqual(self.grant()["verified"],1)
        self.assertEqual(self.wix.post.call_count,15)

    def test_prior_decisions_protected(self):
        for state in ("CANCELED","REJECTED","APPROVED","PENDING"):
            self.current.return_value={"fictional":state}
            self.assertEqual(self.grant()["verified"],0)
        self.wix.post.assert_not_called()

    def test_wrong_group_blocks_before_first_grant(self):
        self.inventory["16"]["slug"]="other"
        with self.assertRaises(q.Unavailable):
            self.grant()
        self.wix.post.assert_not_called()

    def test_uncertain_stops(self):
        self.wix.post.return_value.status_code=503
        with self.assertRaises(q.Unavailable):
            self.grant()
        self.wix.post.assert_called_once()
