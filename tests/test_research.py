import sqlite3
import unittest
from unittest.mock import Mock, patch
from salus_research import workspace, search_register


class ResearchTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
          CREATE TABLE users(id,tenant_id,role,status,sensitivity_clearance);
          CREATE TABLE assessments(id INTEGER,tenant_id,name,status,target_completion,classification);
          CREATE TABLE assessment_access(user_id,assessment_id);
          INSERT INTO users VALUES(5,1,'Assessment Director','Active','Standard');
          INSERT INTO assessments VALUES(1,1,'A','Draft','','Standard'),(2,2,'B','Draft','','Standard'),
            (3,1,'C','Draft','','Sensitive'),(4,1,'D','Draft','','Standard'),(5,1,'E','Draft','','Unknown');
          INSERT INTO assessment_access VALUES(5,1),(5,2),(5,3),(6,4),(5,5);
        """)
        self.ctx = dict(auth_mode='oidc',role='Assessment Director',user_id=5,
                        tenant_id=1,clearance='Standard',username='staff')
        self.log = Mock()
        self.source = Mock()
        self.source.read_text.return_value = '| GEO-001 | [Example](https://example.org) | Asia | Weather |'

    def read(self, aid=None, **override):
        return workspace(self.db,dict(self.ctx,**override),aid,'Asia',0,self.log,self.source,search=True)

    def test_shortcuts_work_without_register(self):
        self.assertNotIn('research',workspace(self.db,self.ctx,1,'',0,self.log,self.source))
        self.source.read_text.assert_not_called()

    def test_denial_before_search(self):
        for aid in (2,3,4,5,999):
            self.assertRaises(PermissionError,self.read,aid)
        self.source.read_text.assert_not_called()

    def test_roles(self):
        for role in ('Client Executive','Contributor','Program Owner','Auditor','Other'):
            self.db.execute('UPDATE users SET role=?',(role,))
            self.assertRaises(PermissionError,self.read,1,role=role)

    def test_identity(self):
        for o in (dict(auth_mode='prototype'),dict(tenant_id=2),dict(user_id=None),dict(clearance='Sensitive')):
            self.assertRaises(PermissionError,self.read,1,**o)
        self.db.execute("UPDATE users SET status='Inactive'")
        self.assertRaises(PermissionError,self.read,1)

    def test_no_admin_fallback(self):
        self.db.execute("UPDATE users SET role='System Administrator'")
        self.db.execute('DELETE FROM assessment_access')
        self.assertRaises(PermissionError,self.read,role='System Administrator')

    def test_list_and_revocation(self):
        self.assertEqual([1],[a['id'] for a in self.read()['assignments']])
        self.db.execute('DELETE FROM assessment_access')
        self.assertRaises(PermissionError,self.read,1)

    def test_source_and_audit(self):
        result = self.read(1)['research']
        self.assertEqual('Example',result['items'][0]['source'])
        self.assertNotIn('Asia',str(self.log.call_args))
        self.assertEqual(1,self.log.call_args.kwargs['tenant_override'])

    def test_private_chat_mapping(self):
        token='11111111-1111-1111-1111-111111111111'
        with patch.dict('os.environ',{'SALUS_STAFF_CHAT_1_5_OSINT':token,
                'SALUS_STAFF_CHAT_1_5_LIBRARY':token+'?query=x',
                'SALUS_STAFF_CHAT_1_6_ROLLOUT':token,
                'SALUS_STAFF_CHAT_2_5_ROLLOUT':token},clear=True):
            self.assertNotIn('chats',self.read())
            self.assertEqual({'OSINT':'codex://threads/'+token},self.read(1)['chats'])
            self.assertRaises(PermissionError,self.read,4)

    def test_advon_chat_scope(self):
        token='22222222-3333-4444-5555-666666666666'
        key='SALUS_STAFF_CHAT_1_5_ADVON'
        with patch.dict('os.environ',{key:token},clear=True):
            self.assertNotIn('chats',self.read())
            self.assertEqual({'ADVON':'https://chatgpt.com/c/'+token},self.read(1)['chats'])
            self.assertRaises(PermissionError,self.read,4)
        for env in ({key:token+'?case=41'}, {key:'https://example.invalid/'},
                    {'SALUS_STAFF_CHAT_1_6_ADVON':token}, {'SALUS_STAFF_CHAT_2_5_ADVON':token}):
            with patch.dict('os.environ',env,clear=True):
                self.assertEqual({},self.read(1)['chats'])

    def test_page(self):
        self.assertEqual(1,search_register('| CLINIC-F94DD22E0DCB | Example | Asia | Weather |','')['total'])
        md='\n'.join('| GEO-%03d | Example | Asia | Weather |'%i for i in range(27))
        self.assertEqual(7,len(search_register(md,'weather ASIA',20)['items']))
        self.assertEqual(0,search_register(md,'absent')['total'])
