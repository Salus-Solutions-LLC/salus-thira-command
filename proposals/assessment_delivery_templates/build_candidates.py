"""Build member-neutral successors from pinned retained Word design authorities.

Writes authoring templates, never populated assessments or release decisions.
No network, runtime, reader, source qualification or message operations.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from hashlib import sha256
import json
import importlib.util
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from lxml import etree as E

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
_format_spec=importlib.util.spec_from_file_location('salus_template_format_controls',Path(__file__).with_name('format_controls.py'))
FORMAT=importlib.util.module_from_spec(_format_spec)
_format_spec.loader.exec_module(FORMAT)
REFERENCE_HASH = 'a1fae0f2187c0b7de74246de70203b6f40f172434bc197127ef30e907153d3a1'
THIRA_HASH = '29b896804c44b56d5a32ba377fe557b676649fac88c83d674be77ea088b81ff8'
OUTPUTS = {'SalCAPA': 'SalCAPA_Integrated_Assessment_Template.docx',
           'SalINTEL': 'SalINTEL_Internal_Evidence_Template.docx',
           'SalTHIRA': 'SalTHIRA_Internal_Risk_Template.docx',
           'SalOPS': 'SalOPS_Internal_Options_Template.docx'}
PASSES = ['Source coverage', 'Qualification and provenance', 'Methodology and assumptions',
          'Scenario and capability logic', 'Coordination and affected people',
          'Alternatives and unintended consequences', 'Operational legal and financial reasoning',
          'Evidence to decision and report consistency']


def el(tag, **attrs):
    node = E.Element(f'{{{W}}}{tag}')
    for k, v in attrs.items(): node.set(f'{{{W}}}{k}', str(v))
    return node


def paragraph(text='', style=None, size=None, font=None, bold=False):
    p = el('p'); props = el('pPr'); p.append(props)
    if style: props.append(el('pStyle', val=style))
    run = el('r'); p.append(run)
    if size or font or bold:
        rp = el('rPr'); run.append(rp)
        if font: rp.append(el('rFonts', ascii=font, hAnsi=font))
        if size: rp.append(el('sz', val=size * 2))
        if bold: rp.append(el('b'))
    t = el('t'); t.text = text; run.append(t)
    return p


def heading(text, level=1): return paragraph(text, f'Heading{level}')


def prompt(text): return paragraph(f'[{text}]')


def table(headers, rows, widths=None, controls=False, tag='entry'):
    widths = widths or [9360 // len(headers)] * len(headers)
    t = el('tbl'); props = el('tblPr'); t.append(props)
    props.append(el('tblW', w=sum(widths), type='dxa'))
    props.append(el('tblLayout', type='fixed'))
    borders = el('tblBorders'); props.append(borders)
    for name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        borders.append(el(name, val='single', sz=4, color='D9D9D9'))
    margins = el('tblCellMar'); props.append(margins)
    for name in ['top', 'bottom']: margins.append(el(name, w=90, type='dxa'))
    for name in ['left', 'right']: margins.append(el(name, w=100, type='dxa'))
    grid = el('tblGrid'); t.append(grid)
    for width in widths: grid.append(el('gridCol', w=width))
    for ri, row in enumerate([headers, *rows]):
        tr = el('tr'); t.append(tr); tp = el('trPr'); tr.append(tp)
        tp.append(el('cantSplit'))
        if ri == 0: tp.append(el('tblHeader'))
        for ci, value in enumerate(row):
            tc = el('tc'); tr.append(tc); cp = el('tcPr'); tc.append(cp)
            cp.append(el('tcW', w=widths[ci], type='dxa')); cp.append(el('vAlign', val='center'))
            cp.append(el('shd', fill='EEF1F4' if ri == 0 else ('F8F9FA' if ri % 2 else 'FFFFFF')))
            p = paragraph(value, size=10 if ri == 0 else 11, font='Arial' if ri == 0 else 'Times New Roman')
            spacing = el('spacing', before=0, after=0, line=240, lineRule='auto'); p[0].append(spacing)
            if ri == 0: p[0].append(el('jc', val='center'))
            if controls and ri > 0 and ci > 0:
                sdt = el('sdt'); sp = el('sdtPr'); sdt.append(sp)
                sp.append(el('tag', val=f'{tag}.{ri}.{ci}')); sp.append(el('text'))
                content = el('sdtContent'); sdt.append(content); content.append(p); tc.append(sdt)
            else: tc.append(p)
    return t


def tab(nodes, headers, rows, widths=None, **kw):
    nodes.append(table(headers, rows, widths, **kw))
    # An actual spacer paragraph prevents the next sentence sticking to a table.
    p = paragraph(); p[0].append(el('spacing', before=120, after=120)); nodes.append(p)


def common_limits():
    return [heading('Scope and source basis'),
        prompt('Record authorized level and band, decision unit, included and excluded operations, affected people, activity, date and prerequisite assessment status. Band A covers one integrated decision unit; B compares separately analyzed units; C establishes priorities for a named group from unit-specific evidence. Level 1 is documentary; Level 2 requires the relevant qualified Level 1 and separately authorized field work; Level 3 requires the relevant qualified Level 2 and separately authorized specialist work. Preserve current approved Access or Standard scope where applicable; do not infer pricing or included implementation.'),
        prompt('Select complete source consideration or the Charter-permitted bounded Level 1A alternative. State cutoff, actual originals and portions reviewed, inaccessible and unreviewed locations, known material contrary evidence and the decision effect of each gap. Unknown corpus contents may change a finding.'),
        prompt('For the first review of Member documents say first review. Otherwise compare exact Member editions and material differences. Do not put Salus report-production history in the Member change account.'),
        paragraph('Authoring template only. Every bracketed entry is unresolved. Instructions, self-report, observation and analyst inference establish different facts. No approval, performance or source qualification is prefilled.')]


def financial(nodes):
    nodes += [heading('6 Client financial worksheet'), paragraph('Use one scope, currency and period. Enter client figures only where known; unknown is not zero. Compare cost-effectiveness when monetary benefit cannot be supported. Do not calculate ROI, an insurance saving or avoided loss without a defensible basis. These editable inputs do not authorize spending.')]
    tab(nodes, ['Scope item', 'Client entry'], [[x, '[Enter or mark unknown]'] for x in ['Decision unit and scope', 'Currency and evidence date', 'First period', 'Later comparison period', 'Prepared by and reviewed by']], [3600,5760], controls=True, tag='finance.scope')
    tab(nodes, ['Finding', 'One-time cost', 'First-period recurring', 'Later-period recurring'], [['[F-ID]', '[Amount]', '[Amount]', '[Amount]']], [1500,2400,2730,2730], controls=True, tag='finance.cost')
    tab(nodes, ['Finding', 'Staff hours', 'Volunteer hours', 'Rate source and basis'], [['[F-ID]', '[Hours]', '[Hours]', '[Source date and assumption]']], [1500,2200,2200,3460], controls=True, tag='finance.time')
    tab(nodes, ['Resource question', 'Client entry'], [[x, '[Record evidence or unknown]'] for x in ['Existing or lower-cost alternative', 'Benefit and observable outcome', 'Donated resource or shared-capacity limit']], [3600,5760], controls=True, tag='finance.alternative')
    tab(nodes, ['Budget input', 'Client entry'], [[x, '[Amount and source]'] for x in ['First-period applicable budget', 'Later-period applicable budget', 'Budget source and exclusions']], [3600,5760], controls=True, tag='finance.budget')
    nodes.append(paragraph('First-period option cost = allocated one-time cost + allocated first-period recurring cost. Budget share = option cost / applicable nonzero budget × 100. Use matching periods, currencies and denominators. An existing salary is not automatically an incremental cost.'))
    tab(nodes, ['Decision input', 'Client entry'], [[x, '[Record role basis and limits]'] for x in ['Approval and payment timing', 'Insurance reimbursement or deductible', 'Shared-resource allocation and double-count check']], [3600,5760], controls=True, tag='finance.authority')
    tab(nodes, ['Sensitivity', 'Client entry'], [[x, '[State effect and evidence]'] for x in ['Duration rate or unavailable partner', 'Reasonable alternative and tradeoff', 'Capability outcome and residual limit']], [3600,5760], controls=True, tag='finance.sensitivity')


def report(capabilities):
    n = [heading('How to use this report'), paragraph('SalCAPA integrates decisions; SalINTEL establishes evidence; SalTHIRA examines consequence and priority; SalOPS develops feasible action and proof. Their controlled internal records support this single report. Read the leadership brief first, the findings for reasoning and the appendices for detailed support.')]
    sections = ['1 Leadership brief', '2 Scope and documented strengths', '3 Coordination through the incident', '4 Findings and recommendations', '5 Implementation and verification', '6 Client financial worksheet', '7 Open questions and limitations', '8 Method sources and review history']
    n.append(paragraph('Reading route'))
    for i, name in enumerate(sections):
        p=paragraph(); link=el('hyperlink', anchor=f'section_{i+1}');run=el('r');t=el('t');t.text=name;run.append(t);link.append(run);p.append(link);n.append(p)
    def section(title, number):
        p=heading(title);p.insert(1,el('bookmarkStart',id=number,name=f'section_{number}'));p.append(el('bookmarkEnd',id=number));n.append(p)
    section(sections[0],1)
    n += [prompt('State the principal conclusion, documented strengths, first consequential decision and material uncertainty in plain language. List immediate consequential needs first; stable finding IDs are not urgency ranks.'), prompt('State which decision the Member can make now, who decides and what proof would show benefit. Distinguish priority, evidence confidence, implementation and approval.')]
    tab(n,['Decision and finding','Why now and evidence limit','Owner and next proof'],[['[D-ID / F-ID]','[Consequence alternatives and uncertainty]','[Role authority status and verification]']],[2200,3700,3460])
    section(sections[1],2);n += common_limits()[1:]
    tab(n,['Research stream','Actual review and cutoff','Limit and decision effect'],[[s,'[Original edition portion and status]','[Missing contrary material or use limit]'] for s in ['Member documents and intake','Knowledge Library','Public and OSINT sources','Thought-leader or expert methods']],[2300,3500,3560])
    section(sections[2],3)
    n += [prompt('Trace people, messages, authority, accepted tasks and continuing care through the event, degraded conditions and return to service. Address accessible assistance and reunification where applicable. Identify jurisdiction-specific competent-authority questions without asserting an unreviewed duty.')]
    tab(n,['Affected person','Organization or ERT','Responder or partner'],[['[What was received understood and possible]','[Duty retained and follow-up owner]','[Particular task actually accepted]'],['[Accessible assistance and family update]','[Accountability through movement and release]','[Authority limit and return conditions]']])
    section(sections[3],4)
    n += [heading('F-ID Finding title',2),prompt('Evidence class and supporting basis: identify source and locator, what it establishes, current applicability and the strongest contrary explanation.'),prompt('Explain who is affected, consequence, priority and reasoning without implying an observed failure from missing proof.'),prompt('Recommendation and alternatives: compare current practice, no action and feasible methods; challenge assumptions and unintended consequences. Identify proposed owner, authority and conditions.'),prompt('Operational legal and financial account: record relevant facts, professional referral, cost drivers, client inputs, resource competition and residual uncertainty. No unsupported probabilities or ROI.'),prompt('Resources and proof: state the action or service, accountable role, dependencies, expected outcome, paired decision checklist, test method and reconsideration trigger. Recommendations are not completed implementation.')]
    tab(n,['Decision check','Evidence needed'],[['[Specific F-ID action]','[Accepted task outcome record or remaining uncertainty]']],[3500,5860])
    section(sections[4],5)
    tab(n,['Sequence and option','Role dependency and resources','Proof and remaining limit'],[['[Immediate decision]','[Competent authority and existing resource]','[F-ID-specific evidence]'],['[Next feasible action]','[Approved owner partner capacity and cost basis]','[Observable benefit and residual risk]'],['[Restart and continuing care]','[Service lead retained duties and temporary restrictions]','[Service-specific restart conditions]']],[2500,3500,3360])
    n += [prompt('Explain what Salus can provide, what the assessment already includes, and what needs separate scope, qualifications, quote and authorization. Optional services are not a prerequisite to receiving this assessment.')]
    financial(n)
    # Financial heading already supplies section 6; add a bookmark without another heading.
    for p in n:
        if ''.join(p.xpath('.//w:t/text()',namespaces=NS))==sections[5]:
            p.insert(1,el('bookmarkStart',id=6,name='section_6'));p.append(el('bookmarkEnd',id=6));break
    section(sections[6],7)
    tab(n,['Question or limitation','Decision effect','Existing input and owner'],[['[Q-ID; open partial or answered]','[What can and cannot be concluded]','[Existing record scoped confirmation or no record held]']],[2400,3500,3460])
    n += [paragraph('The Member need not create new plans, reconstructed logs, budgets or exercises merely to answer an existing-record request. Missing observations leave performance unverified. An authority question may remain a finding; do not endorse the affected procedure as approved.')]
    section(sections[7],8)
    n += [heading('Six SalTHIRA steps and five mission areas',2),prompt('Retain source-bound scenario context, capability targets, actual capability evidence, gaps/options and the impact of proposed changes through all six approved steps. Screen Prevention, Protection, Response, Recovery and Mitigation; delivery groupings do not replace them.'),heading('Core capability applicability',2)]
    tab(n,['Capability','Applicability and priority','Evidence limit and role'],[[c,'[Applicable conditional or N/A with reason]','[Source direct partner role and next proof]'] for c in capabilities],[3700,2600,3060])
    n += [heading('Source account and transfer limits',2),prompt('Provide the exact source IDs, originals, dates, portions read, contradictions, missing links, rights, qualified uses and exclusions. Distinguish source metadata, reading and qualified use. State full or bounded basis and how unknown sources could change a finding. Cross-sector methods require scope, population, jurisdiction and rights tests.'),heading('Review history and release',2),prompt('Record confirmed actual personnel reviews, Investigator participation, role overlap, exact editions and dispositions. Count source-use decisions separately from human review events, eight substantive reviews, editorial checks and automation. Report unavailable specialist/unfamiliar-reader feedback. Never prefill a review as performed.'),prompt('Record original acceptance time, unchanged deadline, actual return and breach if any. Identify exact-file acceptance scope and renderer limits, owner approval, permission to send and actual issue separately. Reader remains disabled unless separately authorized.'),prompt('Record presentation-method applicability and useful perspectives, comparison, timeline and accessible graphics; do not duplicate the same explanation for every aid. Retain all material analysis and current Charter formatting.')]
    return n


def internal(product, capabilities):
    n=[paragraph('Restricted internal analytical authoring record. This is not a compulsory additional client report. Complete the same-level analytical and human qualification gates before integrating a consequential conclusion into SalCAPA.'),*common_limits()]
    plans={
      'SalINTEL': [('Evidence inventory','Record exact originals, versions, portions read, identity joins, custody, rights, currency, material links and contrary evidence. Keep Member data restricted.'),('Four research streams','Record Member/intake, Knowledge, public/OSINT and expert/thought-leader streams. Search Member aliases and responsible partner identities; a hit count is not original review.'),('Qualified use and contradictions','For each consequential use record original evidence, competing explanations, rights, applicability and the qualified human decision. Reuse approvals only within their original limits.'),('Handoff to SalTHIRA','Link source and claim IDs, evidence class, uncertainty and decision-changing collection questions. Distinguish a written instruction, report, observation, guidance and inference.')],
      'SalTHIRA': [('Step 1 Identify threats and hazards','Use the defined decision unit and qualified source context; do not invent incident likelihood.'),('Step 2 Give threats and hazards context','Follow credible event conditions, affected people, accessibility, concurrent demand, handoffs, continuing care and degraded operation.'),('Step 3 Establish capability targets','Distinguish a proposed outcome, Member-agreed target and observed result; identify the actual denominator, authority and source.'),('Step 4 Assess capabilities','Compare source-specific evidence with targets; instructions and missing performance proof do not demonstrate failure or success.'),('Step 5 Identify risks and address gaps','Compare methods, current practice, no action, alternative controls, unintended consequences, authority and resources.'),('Step 6 Describe the impact of changes','Explain decision effects, residual uncertainty, timing, operational/legal/financial dependencies and what evidence could change the recommendation.'),('Handoff to SalOPS','Preserve scenario, target, gap and finding IDs, priority rationale, contrary explanation, professional limits and required proof.')],
      'SalOPS': [('Feasible options and action sequence','Trace each option to a qualified same-level finding and target. Prioritize consequential immediate decisions before later verification.'),('Coordination and continuing responsibility','Identify the affected person, organization and receiving responder, accepted task, authority and continuing owner through movement, care, release and restart.'),('Operational legal and financial analysis','Keep facts needed for a defensible recommendation, competent professional questions, cost drivers, client input references, alternatives and resource competition together. Use the single editable worksheet in SalCAPA; do not create duplicate figures or invented ROI.'),('Verification and reconsideration','Pair a clear recommendation with an F-ID-specific decision checklist and observable proof. Proposed dates, owners and targets are not actual authorization or outcomes.'),('Included work and optional Salus services','Explain actual service, deliverable, competence, scope, fee/authority status, evidence of benefit and separately authorized next step. Do not present an offered service as performed.'),('Handoff to SalCAPA','Integrate options, decisions, owners, resource basis, retained duties, evidence limits and acceptance proof into the one principal finding home.')]
    }
    for title, instruction in plans[product]:
        n += [heading(title),prompt(instruction)]
        tab(n,['Stable ID and evidence','Decision or work needed','Status limit and next proof'],[['[ID and source locator]','[Reasoned analysis or action]','[Pending; role date and evidence reference]']],[2600,3500,3260])
    if product=='SalTHIRA':
        n += [heading('Five mission areas'),prompt('Record Prevention, Protection, Response, Recovery and Mitigation applicability and analysis. Four work groupings are not mission areas.'),heading('All 32 capability dispositions')]
        tab(n,['Capability','Disposition','Evidence role and limit'],[[c,'[Applicable conditional or N/A with reason]','[Source and next proof]'] for c in capabilities],[3900,2300,3160])
    n += [heading('Review and closeout evidence'),prompt('Reference actual substantive review purposes, evidence, corrections and qualifications; no prefilled completed pass or human approval. Retain the original 24-hour deadline, material open items and protected-action boundaries. Use the startup checklist and do not restart a full production cycle for every source.')]
    return n


def build(reference: Path, thira_reference: Path, output: Path):
    reference=reference.resolve();thira_reference=thira_reference.resolve();output=output.resolve()
    if sha256(reference.read_bytes()).hexdigest()!=REFERENCE_HASH: raise ValueError('Retained SalCAPA design authority hash mismatch')
    if sha256(thira_reference.read_bytes()).hexdigest()!=THIRA_HASH: raise ValueError('Retained SalTHIRA capability authority hash mismatch')
    if output in (reference.parent, thira_reference.parent): raise ValueError('Use a separate candidate output directory')
    if any((output/name).exists() for name in OUTPUTS.values()):
        raise FileExistsError('Do not overwrite an accepted or earlier candidate artifact')
    if sha256(FORMAT.LOCKUP.read_bytes()).hexdigest()!=FORMAT.LOCKUP_SHA:
        raise ValueError('Approved footer lockup identity drift')
    with ZipFile(thira_reference) as z:
        r=E.fromstring(z.read('word/document.xml'))
        rows=r.findall('.//w:tbl',NS)[3].findall('w:tr',NS)[1:]
        capabilities=[''.join(row.findall('w:tc',NS)[0].xpath('.//w:t/text()',namespaces=NS)).strip() for row in rows]
        capabilities=[value for value in capabilities if value]  # Reference has two empty layout rows.
    if len(capabilities)!=32: raise ValueError('Expected all 32 approved capability entries')
    with ZipFile(reference) as z: infos=z.infolist(); original={i.filename:z.read(i.filename) for i in infos}
    output.mkdir(parents=True,exist_ok=True);manifest=[]
    for product, filename in OUTPUTS.items():
        parts=original.copy();r=E.fromstring(parts['word/document.xml']);body=r.find('w:body',NS)
        original_children=list(body);section_paragraphs=[deepcopy(p) for p in original_children if p.find('w:pPr/w:sectPr',NS) is not None]
        if len(section_paragraphs)!=2: raise ValueError('Reference must retain cover, blank-page and body sections')
        final_section=deepcopy(body.find('w:sectPr',NS));logo=deepcopy(original_children[0])
        body.clear();body.append(logo)
        title='[Protected Member] SalCAPA Assessment Level [level and band]' if product=='SalCAPA' else f'[Protected Member] {product} Internal Analytical Record'
        cover = table(['Control','Handling'], [
            ['Permitted viewers','[Authorized Member decision makers and Salus reviewers; role-limited sharing]'],
            ['Record and source handling','[One governed report identity; restricted annexes and original source rights retained]'],
            ['Approval and issue','[Qualification, exact-file acceptance, owner approval and sending remain separate]']], [2600,6760])
        front = [paragraph(title,'Title'),
                 prompt('State the assessment purpose, decision unit and intended reader.'),
                 prompt('Give the principal conclusion, immediate decision and material uncertainty in plain language.'),
                 paragraph('Controlled authoring template  |  Version 1.0  |  28 November 2026'),
                 paragraph('Unpopulated template; no completed assessment or approval implied.'),
                 paragraph('Prepared for [authorized review audience]  |  Prepared by the Salus Investigator  |  Salus Confidential')]
        for node in [*front,cover,*section_paragraphs]:body.append(node)
        for node in (report(capabilities) if product=='SalCAPA' else internal(product,capabilities)): body.append(node)
        body.append(final_section)
        # Preserve media/relationships/page furniture. Add the missing logo alternative description.
        for node in r.iter():
            if E.QName(node).localname=='docPr': node.set('descr','Salus Solutions logo');node.set('title','Salus Solutions')
        parts['word/document.xml']=E.tostring(r,encoding='UTF-8',xml_declaration=True,standalone=True)
        styles=E.fromstring(parts['word/styles.xml'])
        for s in styles.findall('w:style',NS):
            sid=s.get(f'{{{W}}}styleId')
            if sid not in ['Normal','Title','Heading1','Heading2']:continue
            rp=s.find('w:rPr',NS)
            if rp is None: rp=el('rPr');s.append(rp)
            for child in list(rp):
                if E.QName(child).localname in ['rFonts','sz','szCs','color']:rp.remove(child)
            font='Times New Roman' if sid=='Normal' else 'Arial';size={'Normal':24,'Title':36,'Heading1':28,'Heading2':24}[sid]
            rp.extend([el('rFonts',ascii=font,hAnsi=font),el('sz',val=size),el('szCs',val=size),el('color',val='000000')])
            if sid.startswith('Heading'):
                pp=s.find('w:pPr',NS)
                if pp is None:pp=el('pPr');s.insert(0,pp)
                for child in list(pp):
                    if E.QName(child).localname in ['spacing','contextualSpacing']:pp.remove(child)
                pp.extend([el('spacing',before=240,after=240 if sid=='Heading1' else 120),el('contextualSpacing',val=0)])
        parts['word/styles.xml']=E.tostring(styles,encoding='UTF-8',xml_declaration=True,standalone=True)
        for name in list(parts):
            if name.startswith(('word/header','word/footer')) and name.endswith('.xml'):
                root=E.fromstring(parts[name])
                for t in root.findall('.//w:t',NS):
                    if t.text:t.text=t.text.replace('SalCAPA',product)
                for fld in root.findall('.//w:fldChar',NS):fld.set(f'{{{W}}}dirty','true')
                parts[name]=E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
        settings=E.fromstring(parts['word/settings.xml']);update=settings.find('w:updateFields',NS)
        if update is None:update=el('updateFields');settings.append(update)
        update.set(f'{{{W}}}val','true');parts['word/settings.xml']=E.tostring(settings,encoding='UTF-8',xml_declaration=True,standalone=True)
        core=E.fromstring(parts['docProps/core.xml'])
        for child in core:
            if E.QName(child).localname in ['creator','lastModifiedBy']:child.text='Salus Investigator'
            if E.QName(child).localname=='title':child.text=title
        parts['docProps/core.xml']=E.tostring(core,encoding='UTF-8',xml_declaration=True,standalone=True)
        parts=FORMAT.apply(parts)
        target=output/filename
        if target.exists():raise FileExistsError('Do not overwrite an accepted or earlier candidate artifact')
        with ZipFile(target,'w') as z:
            for info in infos:z.writestr(info,parts[info.filename])
            for name in sorted(set(parts)-set(original)):
                info=ZipInfo(name,date_time=(2026,11,30,0,0,0));info.compress_type=ZIP_DEFLATED
                z.writestr(info,parts[name])
        changed=[name for name in parts if parts[name]!=original.get(name)]
        manifest.append({'product':product,'file':filename,'sha256':sha256(target.read_bytes()).hexdigest(),'purpose':'integrated client report' if product=='SalCAPA' else 'restricted internal authoring record','changed_parts':changed,'reference_sha256':REFERENCE_HASH,'capability_source_sha256':THIRA_HASH,'status':'Unpopulated authoring asset; adoption requires a matching controlled manifest and acceptance evidence'})
    (output/'template-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    return manifest


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reference',type=Path,required=True);p.add_argument('--thira-reference',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();print(json.dumps(build(a.reference,a.thira_reference,a.output),indent=2))


if __name__=='__main__':main()
