"""Charter typography and page-furniture correction; no substantive text rewrite."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from lxml import etree as E

W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS={'w':W}
BLUE='17365D'
LOCKUP=Path(__file__).resolve().parent/'assets/salus-footer-lockup.png'
LOCKUP_SHA='e88ccb801bb941e04aa14c1dfe61b406dfca73b4b674cc1e932e1d5e5aa18651'

def el(tag,**attrs):
 n=E.Element('{'+W+'}'+tag)
 for k,v in attrs.items():n.set('{'+W+'}'+k,str(v))
 return n

def font(rp,size=20,color='000000'):
 for n in list(rp):
  if E.QName(n).localname in ['rFonts','sz','szCs','color']:rp.remove(n)
 rp.extend([el('rFonts',ascii='Arial',hAnsi='Arial',eastAsia='Arial',cs='Arial'),el('sz',val=size),el('szCs',val=size),el('color',val=color)])

def run(text=None):
 r=el('r');rp=el('rPr');font(rp);r.append(rp)
 if text is not None:
  t=el('t');t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');t.text=text;r.append(t)
 return r

def paragraph(align='center'):
 p=el('p');pp=el('pPr');p.append(pp)
 pp.extend([el('pStyle',val='Footer'),el('spacing',before=0,after=0,line=240,lineRule='auto'),el('jc',val=align)])
 return p

def footer(number):
 root=E.Element('{'+W+'}ftr',nsmap={'w':W,'r':R})
 table=el('tbl');root.append(table);tp=el('tblPr');table.append(tp)
 tp.extend([el('tblW',w=9360,type='dxa'),el('jc',val='center'),el('tblLayout',type='fixed')])
 borders=el('tblBorders')
 for name in ['top','left','bottom','right','insideH','insideV']:borders.append(el(name,val='nil'))
 tp.append(borders);mar=el('tblCellMar')
 for name in ['top','left','bottom','right']:mar.append(el(name,w=0,type='dxa'))
 tp.append(mar);grid=el('tblGrid');table.append(grid)
 for width in [2808,6552]:grid.append(el('gridCol',w=width))
 row=el('tr');table.append(row);rowprops=el('trPr');rowprops.append(el('cantSplit'));row.append(rowprops)
 for i,width in enumerate([2808,6552]):
  cell=el('tc');row.append(cell);cp=el('tcPr');cp.extend([el('tcW',w=width,type='dxa'),el('vAlign',val='center')]);cell.append(cp)
  p=paragraph('left'if i==0 else'right');cell.append(p)
  if i==0:
   rr=run();p.append(rr)
   drawing=E.fromstring(f'''<w:drawing xmlns:w="{W}" xmlns:r="{R}" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="1645920" cy="399757"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="{9000+number}" name="Salus footer lockup" descr="Approved Salus Solutions reticle and name"/><wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="0" name="salus-footer-lockup.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rIdSalusFooterLogo"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="1645920" cy="399757"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing>''')
   rr.append(drawing)
  else:
   p.append(run('Salus Confidential  |  page '))
   for code,tail in [('PAGE',' of '),('NUMPAGES',None)]:
    field=el('fldSimple',instr=code,dirty='true');field.append(run('1'));p.append(field)
    if tail:p.append(run(tail))
 # Word requires a final paragraph after a table; keep it at the same 10-point floor.
 end=paragraph()
 end[0].remove(end[0].find('w:spacing',NS))
 end[0].append(el('spacing',before=0,after=0,line=20,lineRule='exact'));root.append(end)
 return E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)

def apply(parts):
 data=LOCKUP.read_bytes()
 if sha256(data).hexdigest()!=LOCKUP_SHA:raise ValueError('Approved footer lockup identity drift')
 doc=E.fromstring(parts['word/document.xml']);body=doc.find('w:body',NS)
 first=body[0];pp=first.find('w:pPr',NS)
 if pp is None:pp=el('pPr');first.insert(0,pp)
 for n in list(pp):
  if E.QName(n).localname in ['spacing','contextualSpacing']:pp.remove(n)
 pp.append(el('spacing',before=0,after=960))
 for t in doc.findall('.//w:t',NS):
  if t.text=='Controlled authoring template  |  Version 1.0  |  28 November 2026':t.text='Controlled authoring template  |  Version 1.1  |  30 November 2026'
 parts['word/document.xml']=E.tostring(doc,encoding='UTF-8',xml_declaration=True,standalone=True)
 styles=E.fromstring(parts['word/styles.xml'])
 for s in styles.findall('w:style',NS):
  sid=s.get('{'+W+'}styleId')
  if sid not in ['Title','Heading1','Heading2','Header','Footer','HeaderChar','FooterChar']:continue
  rp=s.find('w:rPr',NS)
  if rp is None:rp=el('rPr');s.append(rp)
  size={'Title':36,'Heading1':28,'Heading2':24}.get(sid,20)
  font(rp,size,BLUE if sid in ['Title','Heading1','Heading2']else'000000')
 parts['word/styles.xml']=E.tostring(styles,encoding='UTF-8',xml_declaration=True,standalone=True)
 for name in list(parts):
  if name.startswith('word/header')and name.endswith('.xml'):
   tree=E.fromstring(parts[name])
   for r in tree.findall('.//w:r',NS):
    rp=r.find('w:rPr',NS)
    if rp is None:rp=el('rPr');r.insert(0,rp)
    font(rp)
   parts[name]=E.tostring(tree,encoding='UTF-8',xml_declaration=True,standalone=True)
 rel_ns='http://schemas.openxmlformats.org/package/2006/relationships'
 for number in [1,2,3]:
  parts[f'word/footer{number}.xml']=footer(number)
  rel=E.Element('{'+rel_ns+'}Relationships',nsmap={None:rel_ns})
  E.SubElement(rel,'{'+rel_ns+'}Relationship',Id='rIdSalusFooterLogo',Type=R+'/image',Target='media/salus-footer-lockup.png')
  parts[f'word/_rels/footer{number}.xml.rels']=E.tostring(rel,encoding='UTF-8',xml_declaration=True,standalone=True)
 parts['word/media/salus-footer-lockup.png']=data
 ct_ns='http://schemas.openxmlformats.org/package/2006/content-types'
 types=E.fromstring(parts['[Content_Types].xml'])if'[Content_Types].xml'in parts else E.Element('{'+ct_ns+'}Types',nsmap={None:ct_ns})
 if not any(n.get('Extension')=='png'for n in types):E.SubElement(types,'{'+ct_ns+'}Default',Extension='png',ContentType='image/png')
 for number in [1,2,3]:
  name=f'/word/footer{number}.xml'
  if not any(n.get('PartName')==name for n in types):E.SubElement(types,'{'+ct_ns+'}Override',PartName=name,ContentType='application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml')
 parts['[Content_Types].xml']=E.tostring(types,encoding='UTF-8',xml_declaration=True,standalone=True)
 return parts
