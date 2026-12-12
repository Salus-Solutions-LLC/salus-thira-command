import json
import re
import unittest
from salus_research import REGISTER, search_public_sources, search_register, source_families


class SourceFamilySearch(unittest.TestCase):
    def test_each_dashboard_reference_resolves(self):
        script = (REGISTER.parent / 'static' / 'app.js').read_text(encoding='utf-8')
        disciplines = json.loads(script.split('const researchDisciplines=', 1)[1].split(';', 1)[0])
        self.assertEqual(len(disciplines), 30)
        ids = set()
        for _, _, labels in disciplines:
            refs = re.findall(r'OSINT-[0-9]{3}', labels)
            self.assertTrue(refs)
            ids.update(refs)
        for code in sorted(ids):
            result = search_public_sources(REGISTER, code.lower(), 0)
            self.assertIn(code, [row['id'] for row in result['items']], code)
        self.assertIn('GEO-001', [row['id'] for row in search_public_sources(REGISTER, 'GEO-001', 0)['items']])

    def test_public_family_shape_and_pagination(self):
        source = '| OSINT-002 | [Example](https://example.org) | Validate authority |\n'
        source += '| PRIVATE-001 | Hidden | Internal |\n| OSINT-999 | A | B | C | D | E |'
        rows = list(source_families(source))
        self.assertEqual(len(rows), 1)
        table = '\n'.join(rows + [f'| GEO-{i:03} | Example | Asia | Weather |' for i in range(20)])
        result = search_register(table, 'example')
        self.assertEqual(result['total'], 21)
        self.assertEqual(result['items'][0], dict(id='OSINT-002', source='Example',
                         reach='OSINT Sources & Connectors', use='Validate authority'))
        self.assertEqual([r['id'] for r in search_register(table, 'example', 20)['items']], ['GEO-019'])
