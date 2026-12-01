"""Offline migration regressions; synthetic fixtures are not Member assessments."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
from hashlib import sha256
from lxml import etree as E

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('delivery_templates',ROOT/'proposals/assessment_delivery_templates/build_candidates.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def fixture(path, thira=False):
    w=m.W
    p=lambda text='':f'<w:p><w:r><w:t>{text}</w:t></w:r></w:p>'
    table=lambda values:'<w:tbl>'+''.join('<w:tr><w:tc>'+p(v)+'</w:tc></w:tr>' for v in values)+'</w:tbl>'
    section='<w:p><w:pPr><w:sectPr><w:pgSz w:w="12240" w:h="15840"/></w:sectPr></w:pPr></w:p>'
    if thira:body=table(['a'])*3+table(['Capability','Capability 1','','']+[f'Capability {i}' for i in range(2,33)])
    else:body=''.join(p(x) for x in ['logo','title','metadata','status','heading'])+table(['handling'])+p()+section+section+p('old body')
    body+='<w:sectPr><w:pgSz w:w="12240" w:h="15840"/></w:sectPr>'
    styles=''.join(f'<w:style w:styleId="{s}"><w:rPr><w:rFonts w:asciiTheme="majorHAnsi"/></w:rPr></w:style>' for s in ['Normal','Title','Heading1','Heading2'])
    parts={'word/document.xml':f'<w:document xmlns:w="{w}"><w:body>{body}</w:body></w:document>',
           'word/styles.xml':f'<w:styles xmlns:w="{w}">{styles}</w:styles>',
           'word/settings.xml':f'<w:settings xmlns:w="{w}"/>',
           'word/header1.xml':f'<w:hdr xmlns:w="{w}"><w:p><w:r><w:rPr><w:rFonts w:ascii="Arial"/><w:sz w:val="16"/></w:rPr><w:t>Header fixture</w:t></w:r></w:p></w:hdr>',
           'docProps/core.xml':'<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:creator>Fixture</dc:creator></cp:coreProperties>',
           'word/media/fixture.bin':'preserve this opaque part',
           'word/_rels/document.xml.rels':'preserve this relationship part'}
    with ZipFile(path,'w') as z:
        for k,v in parts.items():z.writestr(k,v)


class AssessmentTemplateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.reference=self.root/'source.docx';self.thira=self.root/'risk.docx'
        fixture(self.reference);fixture(self.thira,True)
        self.addCleanup(patch.stopall)
        patch.object(m,'REFERENCE_HASH',sha256(self.reference.read_bytes()).hexdigest()).start()
        patch.object(m,'THIRA_HASH',sha256(self.thira.read_bytes()).hexdigest()).start()

    def build(self):return m.build(self.reference,self.thira,self.root/'out')

    def document(self,product):
        with ZipFile(self.root/'out'/m.OUTPUTS[product]) as z:return E.fromstring(z.read('word/document.xml'))

    def test_reference_identity_drift_stops_before_writing(self):
        self.reference.write_bytes(self.reference.read_bytes()+b'drift')
        with self.assertRaises(ValueError):self.build()
        self.assertFalse((self.root/'out').exists())

    def test_no_overwrite_or_partial_replacement_of_existing_candidate(self):
        out=self.root/'out';out.mkdir();existing=out/m.OUTPUTS['SalOPS'];existing.write_bytes(b'accepted')
        with self.assertRaises(FileExistsError):self.build()
        self.assertEqual(existing.read_bytes(),b'accepted')
        self.assertEqual(len(list(out.iterdir())),1)

    def test_one_client_report_and_three_internal_records(self):
        manifests=self.build()
        self.assertEqual(sum(r['purpose']=='integrated client report' for r in manifests),1)
        self.assertEqual(sum(r['purpose']=='restricted internal authoring record' for r in manifests),3)
        for product in m.OUTPUTS:
            r=self.document(product)
            self.assertEqual(len(r.findall('.//w:sectPr',m.NS)),3)
            self.assertIn('no completed assessment or approval implied',''.join(r.itertext()))

    def test_capability_migration_retains_32_and_discards_only_empty_layout_rows(self):
        self.build()
        for product in ['SalCAPA','SalTHIRA']:
            r=self.document(product)
            values=r.xpath('.//w:tbl/w:tr/w:tc[1]/w:p/w:r/w:t/text()',namespaces=m.NS)
            self.assertEqual([v for v in values if v.startswith('Capability ') and v[11:].isdigit()],[f'Capability {i}' for i in range(1,33)])

    def test_navigation_and_blank_editable_financial_fields(self):
        self.build();r=self.document('SalCAPA')
        ids={x.get(f'{{{m.W}}}name') for x in r.findall('.//w:bookmarkStart',m.NS)}
        anchors=[x.get(f'{{{m.W}}}anchor') for x in r.findall('.//w:hyperlink',m.NS)]
        self.assertEqual(len(anchors),8);self.assertTrue(set(anchors)<=ids)
        tags=r.xpath('.//w:sdtPr/w:tag/@w:val',namespaces=m.NS)
        self.assertEqual(len(tags),len(set(tags)))
        self.assertEqual(len({tag.split('.')[1] for tag in tags}),7)
        for control in r.findall('.//w:sdt',m.NS):
            self.assertTrue(''.join(control.xpath('.//w:t/text()',namespaces=m.NS)).startswith('['))

    def test_table_headers_are_centered_and_smaller_with_spacer(self):
        self.build();r=self.document('SalCAPA')
        for t in r.findall('.//w:tbl',m.NS):
            cells=t.find('w:tr',m.NS).findall('w:tc',m.NS)
            for c in cells:
                self.assertEqual(c.find('.//w:jc',m.NS).get(f'{{{m.W}}}val'),'center')
                self.assertEqual(c.find('.//w:sz',m.NS).get(f'{{{m.W}}}val'),'20')
        body=list(r.find('w:body',m.NS))
        # Every substantive table has breathing room; cover table is followed by a section break.
        for i,node in enumerate(body):
            if E.QName(node).localname=='tbl':self.assertEqual(E.QName(body[i+1]).localname,'p')

    def test_opaque_source_parts_and_originals_preserved(self):
        original=self.reference.read_bytes();self.build();self.assertEqual(original,self.reference.read_bytes())
        with ZipFile(self.reference) as a,ZipFile(self.root/'out'/m.OUTPUTS['SalCAPA']) as b:
            for name in ['word/media/fixture.bin','word/_rels/document.xml.rels']:self.assertEqual(a.read(name),b.read(name))
            styles=E.fromstring(b.read('word/styles.xml'))
            self.assertEqual(styles.find("w:style[@w:styleId='Normal']/w:rPr/w:sz",m.NS).get(f'{{{m.W}}}val'),'24')

    def test_startup_template_has_no_prefilled_acceptance_or_review(self):
        r=json.loads((ROOT/'templates/assessment_startup_record.json').read_text())
        self.assertEqual(r['holds']['reader'],'disabled');self.assertEqual(r['holds']['sending'],'not_authorized')
        self.assertEqual(r['source_basis']['mode'],'undecided');self.assertIsNone(r['clock']['original_deadline_at'])
        self.assertEqual(len(r['substantive_reviews']),8)
        self.assertTrue(all(p['state']=='not_performed' and not p['evidence_reference'] for p in r['substantive_reviews']))
        self.assertEqual(r['editorial_format_review']['state'],'not_performed')
        self.assertEqual(r['release']['owner_exact_edition_approval'],'pending')

    def test_charter_typography_cover_and_branded_blank_page_footer(self):
        self.build()
        for product,filename in m.OUTPUTS.items():
            with ZipFile(self.root/'out'/filename) as z:
                styles=E.fromstring(z.read('word/styles.xml'))
                for sid in ['Title','Heading1','Heading2']:
                    rp=styles.find(f"w:style[@w:styleId='{sid}']/w:rPr",m.NS)
                    self.assertEqual(rp.find('w:color',m.NS).get(f'{{{m.W}}}val'),'17365D')
                    self.assertEqual(rp.find('w:rFonts',m.NS).get(f'{{{m.W}}}ascii'),'Arial')
                doc=E.fromstring(z.read('word/document.xml'))
                self.assertGreaterEqual(int(doc.find('w:body/w:p/w:pPr/w:spacing',m.NS).get(f'{{{m.W}}}after')),720)
                header=E.fromstring(z.read('word/header1.xml'))
                self.assertEqual(header.find('.//w:rPr/w:sz',m.NS).get(f'{{{m.W}}}val'),'20')
                for n in [1,2,3]:
                    f=E.fromstring(z.read(f'word/footer{n}.xml'))
                    self.assertEqual(len(f.findall('.//w:drawing',m.NS)),1)
                    self.assertEqual([x.get(f'{{{m.W}}}instr') for x in f.findall('.//w:fldSimple',m.NS)],['PAGE','NUMPAGES'])
                    for run in f.findall('.//w:r',m.NS):
                        self.assertEqual(run.find('w:rPr/w:rFonts',m.NS).get(f'{{{m.W}}}ascii'),'Arial')
                        self.assertEqual(run.find('w:rPr/w:sz',m.NS).get(f'{{{m.W}}}val'),'20')
                self.assertEqual(sha256(z.read('word/media/salus-footer-lockup.png')).hexdigest(),m.FORMAT.LOCKUP_SHA)

    def test_footer_asset_identity_drift_stops_before_any_output(self):
        with patch.object(m.FORMAT,'LOCKUP_SHA','0'*64):
            with self.assertRaises(ValueError):self.build()
        self.assertFalse((self.root/'out').exists())

    def test_format_successor_preserves_all_analytical_tables_and_control_ids(self):
        with patch.object(m.FORMAT,'apply',side_effect=lambda parts:parts):
            m.build(self.reference,self.thira,self.root/'prior')
        self.build()
        for filename in m.OUTPUTS.values():
            with ZipFile(self.root/'prior'/filename)as a,ZipFile(self.root/'out'/filename)as b:
                old=E.fromstring(a.read('word/document.xml'));new=E.fromstring(b.read('word/document.xml'))
                self.assertEqual([E.tostring(x,method='c14n')for x in old.findall('w:body/w:tbl',m.NS)],
                                 [E.tostring(x,method='c14n')for x in new.findall('w:body/w:tbl',m.NS)])
                self.assertEqual(old.xpath('.//w:sdtPr/w:tag/@w:val',namespaces=m.NS),new.xpath('.//w:sdtPr/w:tag/@w:val',namespaces=m.NS))
                self.assertEqual(old.xpath('.//w:hyperlink/@w:anchor',namespaces=m.NS),new.xpath('.//w:hyperlink/@w:anchor',namespaces=m.NS))


if __name__=='__main__':unittest.main()
