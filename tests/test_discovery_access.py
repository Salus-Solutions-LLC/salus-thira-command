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

    def test_different_catalog_sizes(self):
        for size in (1, 23, 65):
            with self.subTest(size=size):
                self.boards = {str(i):dict(id=str(i),slug="topic-"+str(i)) for i in range(size)}
                self.inventory.update({k:{**v,"pendingMembersCount":0,"privacyStatus":"PRIVATE",
                                       "accessRestriction":{"type":"ADMIN_APPROVAL"}} for k,v in self.boards.items()})
                self.read.side_effect=[{},dict.fromkeys(self.boards,"JOINED")]
                self.wix.post.reset_mock()
                self.assertEqual(self.grant(),{"verified":size,"unconfirmed":[]})
                self.assertEqual(self.wix.post.call_count,size)

    def test_bad_target_sets_do_not_grant(self):
        board = self.boards["0"]
        for mapping in ({}, {"a":board, "b":board}, {"all-topics":board}):
            self.boards = mapping
            with self.assertRaises(q.Unavailable):
                self.grant()
        self.wix.post.assert_not_called()

    def test_single_request_checks_each_topic(self):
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


class TopicPages(TestCase):
    @staticmethod
    def response(offset, total, **rows):
        response = Mock(status_code=200)
        response.json.return_value = dict(metadata=dict(offset=offset,total=total), **rows)
        return response

    def test_inventory_and_membership_cover_multiple_pages(self):
        wix = Mock()
        ids = [str(i) for i in range(231)]
        wix.post.side_effect = [self.response(i,len(ids),groups=[dict(id=k) for k in ids[i:i+100]])
                                for i in (0,100,200)]
        wix.get.side_effect = [self.response(i,len(ids),memberships=[dict(groupId=k,status="JOINED")
                               for k in ids[i:i+100]]) for i in (0,100,200)]
        self.assertEqual(list(q.inventory(wix)),ids)
        self.assertEqual(q.library_memberships(wix,"fictional"),dict.fromkeys(ids,"JOINED"))
        self.assertEqual([c.kwargs["json"]["query"]["paging"]["offset"]
                          for c in wix.post.call_args_list],[0,100,200])
        self.assertEqual([c.kwargs["params"]["offset"] for c in wix.get.call_args_list],[0,100,200])

    def test_truncated_duplicate_or_changed_inventory_is_unavailable(self):
        first = self.response(0,101,groups=[dict(id=str(k)) for k in range(100)])
        for offset, total, values in [(100,101,[]),(100,101,["0"]),(0,101,["100"]),(100,102,["100","101"])]:
            wix = Mock()
            wix.post.side_effect=[first,self.response(offset,total,groups=[dict(id=k) for k in values])]
            with self.assertRaises(q.Unavailable):
                q.inventory(wix)
