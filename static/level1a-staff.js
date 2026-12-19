/* Staff-only entry to the paid Level 1A report workflow. Server permissions,
 * paid-source checks and exact-version scanner gates remain authoritative. */
const LEVEL1A_STAFF_PRODUCTS=[
  ['SalINTEL','SalINTEL™','SalINTEL Report Template v1.0'],
  ['SalTHIRA','SalTHIRA™','SalTHIRA Report Template v1.0'],
  ['SalOPS','SalOPS™','SalOPS Report Template v3'],
  ['SalCAPA','SalCAPA™','SalCAPA Integrated Report Template v3']
];
const LEVEL1A_CONFORMANCE_CHECKS=[
  ['level_status_and_handoffs','Assessment level and product handoffs'],
  ['evidence_and_provenance','Evidence and provenance'],
  ['uncertainty_and_contradictions','Uncertainty and contrary evidence'],
  ['protected_member_isolation','Protected Member isolation'],
  ['confidentiality_and_audience','Confidentiality and intended audience'],
  ['approved_title_and_brand','Approved title and Salus names'],
  ['arial_headings_times_body','Arial headings and Times body'],
  ['cover_blank_second_page_page_x_of_y','Cover, blank second page, and page count'],
  ['accessibility','Accessibility'],
  ['all_rendered_pages','Every rendered page'],
  ['docx_pdf_print_parity','Word, PDF, and print consistency'],
  ['method_and_template_version','Exact method and template versions'],
  ['qualified_review_and_release_authority','Qualified review and issue authority']
];
const LEVEL1A_PAGE_CHECKS=[
  ['all_pages','Every page inspected at full size'],
  ['native_word','Native Word file checked'],
  ['accessibility','Accessibility checked'],
  ['format_parity','Word, PDF, and print consistency checked'],
  ['member_isolation','Protected Member isolation checked']
];

// These prompts help reviewers use the existing record. No new readiness
// finding, approval, storage, contact or export follows from opening them.
const LEVEL1A_DECISION_PROMPTS={
  SalINTEL:'Which authorized source supports the concern? What is already working, and what evidence could contradict the initial account?',
  SalTHIRA:'Across the six steps, what consequence and capability target matter to this decision? Distinguish missing evidence from a demonstrated gap.',
  SalOPS:'Compare keeping current arrangements, a smaller correction and proposed work. Who can authorize a test, what would count as success and what might the remedy disrupt?',
  SalCAPA:'Can the decision owner explain the agreed boundary, exclusions, alternatives and tradeoffs? Identify the owner, timing, proof and remaining uncertainty for the chosen action.'
};

function level1aDecisionGuide(workspace){
  const messages=LEVEL1A_STAFF_PRODUCTS.map(([key,label])=>
    `<li><strong>${label}</strong> ${LEVEL1A_DECISION_PROMPTS[key]}</li>`).join('');
  const question=workspace.issue
    ? 'What outcome still needs verification?'
    : 'What decision should this assessment support?';
  const lead=workspace.issue
    ? 'Check the released scope and any authorized follow-up. Receipt and task completion alone cannot demonstrate improvement. Reopen a failed check for review.'
    : 'Start with the decision in the agreed scope. Challenge both the concern and the proposed remedy. Record your reasoning in the existing assessment.';
  return `<details class="card" data-decision-guide="staff"><summary>${question}</summary>
    <p>${lead}</p><ul>${messages}</ul>
    <p>Keep Protected Member records within this assignment. Participation, purchase and report receipt give no permission for marketing or reuse of a case.</p>
  </details>`;
}

async function level1aStaffMultipart(url,body){
  const response=await fetch(url,{method:'POST',headers:authHeaders(),body});
  if(!response.ok) throw new Error(await response.text());
  return response.json();
}

function level1aWixTransferCard(){
  if(!['System Administrator','Assessment Director'].includes(currentRole)||
      typeof systemMode==='undefined'||systemMode.auth_mode!=='oidc') return '';
  return `<section class="card" aria-label="Wix paid-order file transfer">
    <h2>Wix paid-order file transfer</h2>
    <p>Use this only for a new, verified $1,495 Wix Level 1A order. SalCAPA checks the current paid order and buyer account before creating a 24-hour, one-file link. The file remains unavailable to assessment staff until Defender marks the exact original Clean.</p>
    <form id="level1a-wix-transfer">
      <label>Wix order ID<input name="order_id" required minlength="36" maxlength="36" autocomplete="off"></label>
      <label>Wix member ID<input name="member_id" required minlength="36" maxlength="36" autocomplete="off"></label>
      <label>Verified buyer email<input name="buyer_email" type="email" required maxlength="254" autocomplete="off"></label>
      <button class="btn" type="submit">Verify paid order and create one-file link</button>
      <button class="btn secondary" type="button" data-wix-check>Check screening</button>
      <p data-wix-status role="status" aria-live="polite"></p>
      <div data-wix-link></div><div data-wix-files></div>
    </form>
  </section>`;
}

function bindLevel1aWixTransfer(){
  document.querySelectorAll('#level1a-wix-transfer').forEach(form=>{
    const status=form.querySelector('[data-wix-status]');
    const link=form.querySelector('[data-wix-link]');
    const files=form.querySelector('[data-wix-files]');
    const order=()=>form.querySelector('[name="order_id"]').value.trim();
    form.onsubmit=async event=>{
      event.preventDefault();
      const button=form.querySelector('button[type="submit"]');
      button.disabled=true;link.replaceChildren();status.textContent='Verifying the paid order and buyer…';
      try{
        const result=await api('/api/staff/wix-level1a/file-requests',{
          method:'POST',body:JSON.stringify({order_id:order(),
            member_id:form.querySelector('[name="member_id"]').value.trim(),
            buyer_email:form.querySelector('[name="buyer_email"]').value.trim()})});
        const field=document.createElement('input');
        field.type='url';field.readOnly=true;field.value=result.upload_url;
        field.setAttribute('aria-label','One-use secure file transfer link');
        link.replaceChildren(field);
        status.textContent='Verified link created. Send it only to the named buyer through an approved private channel. It expires in 24 hours and accepts one file.';
      }catch(exc){status.textContent=`No link was created: ${exc.message}`;}
      finally{button.disabled=false;}
    };
    form.querySelector('[data-wix-check]').onclick=async()=>{
      files.replaceChildren();status.textContent='Checking exact file screening status…';
      try{
        const result=await api(`/api/staff/wix-level1a/orders/${encodeURIComponent(order())}/files`);
        if(!result.files.length){status.textContent='No file requests are recorded for this Wix order.';return;}
        const list=document.createElement('ul');
        result.files.forEach(item=>{
          const row=document.createElement('li');
          row.textContent=`${item.original_name||'Link not used'}: ${item.scan_status||item.request_status}`;
          if(item.scan_status==='Clean'){
            const download=document.createElement('a');
            download.href=`/api/staff/wix-level1a/orders/${encodeURIComponent(order())}/files/${encodeURIComponent(item.request_id)}/download`;
            download.textContent=' Download cleared file';row.appendChild(download);
          }
          list.appendChild(row);
        });
        files.replaceChildren(list);
        status.textContent='Only files marked Clean can be downloaded.';
      }catch(exc){status.textContent=`Screening status is unavailable: ${exc.message}`;}
    };
  });
}

async function level1aStaffView(){
  if(isProtectedMember()||!['System Administrator','Assessment Director','Lead Assessor'].includes(currentRole)){
    $('#content').innerHTML='<div class="notice">This report workspace is limited to assigned Salus staff.</div>';
    return;
  }
  const assessments=await api('/api/level1a/staff/assessments');
  const wixTransfer=level1aWixTransferCard();
  if(!assessments.length){
    const signedIn=(typeof accessState!=='undefined'&&accessState?.username)
      ? `<p>Signed in as ${esc(accessState.username)}.</p>`:'';
    $('#content').innerHTML=`${wixTransfer}<div class="notice">No paid Level 1A report assignment is active for this staff account.
      ${signedIn}<p>Choose the Salus staff account assigned to the existing paid order.</p>
      <a class="btn" href="/api/auth/oidc/start?choose=1">Choose staff account</a></div>`;
    bindLevel1aWixTransfer();
    return;
  }
  let selected=assessments.find(item=>item.id===activeAssessmentId);
  if(!selected){selected=assessments[0];activeAssessmentId=selected.id;}
  let workspace,readiness,error;
  try{
    [workspace,readiness]=await Promise.all([
      api(`/api/assessments/${selected.id}/level1a-report-workspace`),
      api(`/api/assessments/${selected.id}/level1a-report-readiness`)
    ]);
  }catch(exc){error=exc;}
  const choices=assessments.map(item=>
    `<option value="${Number(item.id)}" ${item.id===selected.id?'selected':''}>${esc(item.name||'Assessment')} · ${Number(item.id)}</option>`
  ).join('');
  const selector=`<div class="card"><label>Assessment
    <select id="level1a-staff-assessment">${choices}</select></label>
    <p class="subtle">Select the assessment linked to the already paid Level 1A order. A source check runs before any report file can be staged.</p>
  </div>`;
  if(error){
    $('#content').innerHTML=`${wixTransfer}${selector}<div class="notice" role="status">The selected assessment does not have a verified paid Level 1A report source available to this staff account. ${esc(error.message)}</div>`;
  }else{
    const canDecide=['System Administrator','Assessment Director'].includes(currentRole);
    const cards=LEVEL1A_STAFF_PRODUCTS.map(([key,label,template])=>{
      const current=workspace.products[key]||{};
      const report=current.report,scan=current.draft_scan;
      const archiveScan=current.qa_archive_scan,pdfScan=current.qa_pdf_scan;
      const reportText=report
        ? `<p><strong>Current Word draft:</strong> version ${Number(report.version_no)} · ${esc(report.status)} · SHA-256 <code>${esc(report.content_sha256)}</code></p>`
        : '<p>No current Word draft has been registered.</p>';
      const scanText=scan
        ? `<p><strong>Latest file screening:</strong> ${esc(scan.status)} · SHA-256 <code>${esc(scan.content_sha256)}</code></p>`
        : '<p>No draft file is waiting for screening.</p>';
      const finalButton=scan?.status==='Cleared'
        ? `<button class="btn" type="button" data-finalize-scan="${Number(scan.id)}">Register cleared Word draft</button>`:'';
      const held=scan&&['Malicious','Held','Error','Mismatch'].includes(scan.status)
        ? '<p class="notice">This file remains held. Investigate its exact scan result before submitting a corrected version.</p>':'';
      const draftAwaiting=scan&&['Pending','Cleared'].includes(scan.status);
      const canStage=!draftAwaiting;
      const upload=!canStage?'':`<form class="level1a-staff-draft" data-product="${key}">
        <label>Exact controlled method version<input name="method_version" required maxlength="120" autocomplete="off"></label>
        <label>Exact approved template version<input name="template_version" required maxlength="120" autocomplete="off" placeholder="${esc(template)}"></label>
        <label>Working Word draft (.docx)<input name="file" type="file" accept=".docx,application/vnd.openxmlformats-officedocument.wordprocessingml.document" required></label>
        <div class="form-actions"><button class="btn" type="submit">${report?'Stage revised Word draft':'Stage Word draft'} for screening</button></div>
      </form>`;
      const qaText=report ? `<p><strong>Page-review evidence:</strong> ${current.qa_evidence
        ? `registered · archive SHA-256 <code>${esc(current.qa_evidence.archive_sha256)}</code>`
        : `not registered${archiveScan?` · archive ${esc(archiveScan.status)}`:''}${pdfScan?` · rendered PDF ${esc(pdfScan.status)}`:''}`}</p>`:'';
      const qaAwaiting=archiveScan&&['Pending','Cleared'].includes(archiveScan.status);
      const qaForm=report?.status==='Draft'&&!current.qa_evidence&&!qaAwaiting
        ? `<form class="level1a-staff-qa" data-report-id="${Number(report.id)}">
          <label>Exact page-review archive (.zip) with manifest and rendered PDF
          <input name="file" type="file" accept=".zip,application/zip" required></label>
          <button class="btn" type="submit">Stage page-review evidence for screening</button>
        </form>`:'';
      const qaFinalize=archiveScan?.status==='Cleared'&&pdfScan?.status==='Cleared'
        ? `<button class="btn" type="button" data-finalize-qa="${Number(archiveScan.id)}" data-report-id="${Number(report.id)}">Register cleared page evidence</button>`:'';
      const qaHeld=[archiveScan,pdfScan].some(item=>item&&['Malicious','Held','Error','Mismatch'].includes(item.status))
        ? '<p class="notice">Page evidence remains held. Investigate the exact scan result before submitting a corrected archive.</p>':'';
      const conformanceText=report?`<p><strong>Charter conformance:</strong> ${current.conformance?esc(current.conformance.status):'not recorded'}</p>`:'';
      const reviewText=report?`<p><strong>Human page review:</strong> ${current.review?`${esc(current.review.decision)} · ${esc(current.review.review_mode)}`:'not recorded'}</p>`:'';
      const matrixForm=canDecide&&report?.status==='Draft'&&current.qa_evidence
        ? `<details><summary>Record exact report Charter checks</summary>
          <form class="level1a-staff-matrix" data-report-id="${Number(report.id)}" data-report-sha="${esc(report.content_sha256)}">
          <p>Each item needs an observed result and a specific reason. Pending or not applicable items keep issue closed.</p>
          ${LEVEL1A_CONFORMANCE_CHECKS.map(([id,text])=>`<fieldset data-check="${id}"><legend>${esc(text)}</legend>
            <label>Result<select name="status" required><option value="Pending">Pending</option><option value="Met">Met</option><option value="Not applicable">Not applicable</option></select></label>
            <label>Specific reason<input name="reason" required minlength="8" maxlength="2000"></label></fieldset>`).join('')}
          <label>Overall review summary<textarea name="summary" required minlength="20" maxlength="4000"></textarea></label>
          <button class="btn" type="submit">Record Charter checks for this Word version</button></form></details>`:'';
      const humanReview=canDecide&&report?.status==='Draft'&&current.qa_evidence
        ? `<details><summary>Marc's exact page-review decision</summary>
          <form class="level1a-staff-review" data-report-id="${Number(report.id)}" data-evidence-id="${Number(current.qa_evidence.id)}">
          <p>Only the named human reviewer may complete this after inspecting the exact Word and PDF pages. ChatGPT assistance is not independent human review. Single-operator review requires the protected staff identity and order setting.</p>
          <label>Review mode<select name="review_mode" required><option value="">Choose mode</option><option value="Single-operator">Single-operator</option><option value="Independent">Independent human reviewer</option></select></label>
          <label>Decision<select name="decision" required><option value="">Choose decision</option><option value="Returned">Returned for changes</option><option value="Reviewed">Reviewed</option></select></label>
          ${LEVEL1A_PAGE_CHECKS.map(([id,text])=>`<label><input type="checkbox" name="${id}"> ${esc(text)}</label>`).join('')}
          <label>Qualification basis<textarea name="qualification_basis" required minlength="20" maxlength="2000"></textarea></label>
          <label>Review note<textarea name="review_note" required minlength="20" maxlength="4000" placeholder="For single-operator review, explicitly state single-operator and the source limits."></textarea></label>
          <button class="btn" type="submit">Record human review decision</button></form></details>`:'';
      const newerScan=!!(scan&&report&&scan.content_sha256!==report.content_sha256);
      const stageStatus=scan?.status==='Pending'?'In progress':
        held?'Needs attention':scan?'Done':'Waiting';
      const registerStatus=scan?.status==='Cleared'?'Ready':
        newerScan?'Waiting for newer file':report?'Done':'Waiting';
      const evidenceStatus=current.qa_evidence?'Done':qaHeld?'Needs attention':
        qaFinalize?'Ready':qaAwaiting?'In progress':'Waiting';
      const charterDone=current.conformance?.status==='Marked';
      const reviewDone=current.review?.decision==='Reviewed';
      const reviewStatus=charterDone&&reviewDone?'Recorded':
        current.conformance||current.review?'In progress':'Waiting';
      const issueStatus=workspace.issue
        ? report?.status==='Issued'?'Done':'Retained internally'
        : key==='SalCAPA'?'Waiting':'Waiting for reconciliation';
      const issueTitle=key==='SalCAPA'||report?.status==='Issued'
        ? 'Separate issue decision':'Internal source reconciliation';
      const issueNote=report?.status==='Issued'&&key!=='SalCAPA'
        ? 'This historical report was issued under the earlier delivery model.'
        : key==='SalCAPA'
        ? 'Marc’s integrated-report issue decision appears below the four cards.'
        : 'This analytical record supports the integrated report and is not a client download.';
      const step=(number,title,status,body)=>`<li class="level1a-report-step">
        <div class="level1a-report-step-heading"><strong>${number}. ${title}</strong><span class="level1a-step-status">${status}</span></div>${body}</li>`;
      return `<section class="card"><h3>${label}</h3><p class="subtle">Controlled template: ${esc(template)}</p>
        <ol class="level1a-report-steps" aria-label="${label} report progress">
          ${step(1,'Stage Word draft for screening',stageStatus,
            `${held}${upload}<button class="btn secondary" type="button" data-refresh-staff>Check file status</button>`)}
          ${step(2,'Register cleared Word draft',registerStatus,finalButton)}
          ${step(3,'Add page-review evidence',evidenceStatus,`${qaHeld}${qaFinalize}${qaForm}`)}
          ${step(4,'Record Charter and human review',reviewStatus,`${matrixForm}${humanReview}`)}
          ${step(5,issueTitle,issueStatus,`<p class="subtle">${issueNote}</p>`)}
        </ol>
        <details class="level1a-report-details"><summary>Version, screening, and review details</summary>
          ${reportText}${scanText}${qaText}${conformanceText}${reviewText}</details>
      </section>`;
    });
    const integrated=workspace.products.SalCAPA||{};
    const integratedReport=integrated.report;
    const draftScan=integrated.draft_scan;
    const archive=integrated.qa_archive_scan;
    const pdf=integrated.qa_pdf_scan;
    const newerDraft=draftScan&&draftScan.content_sha256!==integratedReport?.content_sha256;
    const nextAction=draftScan?.status==='Pending'&&newerDraft
      ? 'Wait for Word screening to finish.'
      : draftScan?.status==='Cleared'&&newerDraft
      ? 'Register the cleared integrated Word draft.'
      : newerDraft&&['Malicious','Held','Error','Mismatch'].includes(draftScan?.status)
      ? 'Investigate the held Word draft before staging another file.'
      : !integratedReport
      ? 'Stage the integrated Word draft for screening.'
      : integrated.qa_evidence?'Record Charter and qualified page review.'
      : ['Malicious','Held','Error','Mismatch'].includes(archive?.status)||
          ['Malicious','Held','Error','Mismatch'].includes(pdf?.status)
      ? 'Investigate the held page evidence before resubmitting.'
      : archive?.status==='Cleared'&&pdf?.status==='Cleared'?'Register the cleared page evidence.'
      : archive?.status==='Pending'||pdf?.status==='Pending'?'Wait for both archive and PDF screening results.'
      : 'Stage the exact page-review archive for this Word version.';
    const integratedStatus=`<div class="notice" aria-label="Integrated report status">
      <strong>Next:</strong> ${esc(nextAction)}
      <p><strong>Current integrated Word:</strong> ${integratedReport
        ? `version ${Number(integratedReport.version_no)} · SHA-256 <code>${esc(integratedReport.content_sha256)}</code>`
        : 'not registered'}</p>
      ${newerDraft?`<p><strong>Newer Word screening:</strong> ${esc(draftScan.status)} · SHA-256 <code>${esc(draftScan.content_sha256)}</code></p>`:''}
      <p><strong>Page-review archive:</strong> ${integrated.qa_evidence
        ? `registered · SHA-256 <code>${esc(integrated.qa_evidence.archive_sha256)}</code>`
        : archive
          ? `${esc(archive.status)} · SHA-256 <code>${esc(archive.group_sha256)}</code> · rendered PDF ${esc(pdf?.status||'not received')}`
          : 'not staged'}</p></div>`;
    const blockers=(readiness.blockers||[]).map(item=>`<li>${esc(item)}</li>`).join('');
    const canReconcile=canDecide&&LEVEL1A_STAFF_PRODUCTS.every(([key])=>
      workspace.products[key]?.report?.status==='Draft');
    const reconcileForm=canReconcile?`<details><summary>Compare SalCAPA with the three exact source reports</summary>
      <form id="level1a-staff-reconcile">
        <p>For each product, compare the current Word version with SalCAPA. Unresolved differences keep issue closed.</p>
        ${LEVEL1A_STAFF_PRODUCTS.filter(([key])=>key!=='SalCAPA').map(([key,label])=>{
          const source=workspace.products[key].report;
          return `<fieldset data-source="${key}"><legend>${label} · version ${Number(source.version_no)} · SHA-256 <code>${esc(source.content_sha256)}</code></legend>
            <label>Alignment<select name="alignment" required><option value="Unresolved">Unresolved</option><option value="Aligned">Aligned</option><option value="Qualified difference">Qualified difference</option></select></label>
            <label>Evidence and explanation<textarea name="explanation" required minlength="20" maxlength="2000"></textarea></label></fieldset>`;
        }).join('')}
        <label>Comparison summary<textarea name="summary" required minlength="20" maxlength="4000"></textarea></label>
        <button class="btn" type="submit">Record source comparison</button>
      </form></details>`:'';
    const comparisonText=workspace.reconciliation
      ? `Latest analytical-source comparison: ${esc(workspace.reconciliation.status)} · record SHA-256 <code>${esc(workspace.reconciliation.record_sha256)}</code>`
      : 'No analytical-source comparison has been recorded.';
    const issueForm=canDecide&&readiness.blockers?.length===0
      ? `<details><summary>Marc's separate report issue decision</summary>
        <form id="level1a-staff-issue">
          <p>The exact four Word versions below passed the automated checks. Marc must still confirm substantive qualification and personally authorize release to the named paid buyer. Only the integrated SalCAPA report is delivered; the other three are internal analytical records.</p>
          <ul>${LEVEL1A_STAFF_PRODUCTS.map(([key,label])=>{
            const report=workspace.products[key].report;
            return `<li>${label}: version ${Number(report.version_no)} · SHA-256 <code>${esc(report.content_sha256)}</code></li>`;
          }).join('')}</ul>
          <p>Recipient is the paid buyer account on order L1A-${Number(workspace.order_id)}.</p>
          <label>Human issue basis<textarea name="issue_basis" required minlength="40" maxlength="4000"></textarea></label>
          <label><input type="checkbox" name="confirm" required> I have reviewed these exact records and authorize the integrated SalCAPA report for the named buyer.</label>
          <button class="btn" type="submit">Issue integrated SalCAPA report</button>
        </form></details>`:'';
    const issuedText=workspace.issue
      ? `<p><strong>Latest issued packet:</strong> ${Number(workspace.issue.id)} · SHA-256 <code>${esc(workspace.issue.record_sha256)}</code>. A qualified successor requires new exact versions for changed records and a separate issue decision. Named buyer delivery and acknowledgment still require verification.</p>`:'';
    $('#content').innerHTML=`${wixTransfer}
      <div class="card cop-hero"><span>Salus staff · Level 1A Assessment</span><h2>Prepare the integrated report and analytical records</h2>
        <p>Use the existing paid order. Stage each exact Word file for private screening, then register only a cleared version. The SalINTEL, SalTHIRA and SalOPS records remain internal. Drafts remain staff-only; a separate human decision is required to issue the integrated SalCAPA report.</p></div>
      ${selector}
      <div class="notice"><strong>Paid source verified:</strong> order L1A-${Number(workspace.order_id)} · assessment ${Number(workspace.assessment_id)} · source SHA-256 <code>${esc(workspace.source_record_sha256)}</code></div>
      ${integratedStatus}
      ${level1aDecisionGuide(workspace)}
      <p id="level1a-staff-message" role="status" aria-live="polite"></p>
      <div class="grid two-col">${cards[3]}</div>
      <details><summary>Internal analytical records: SalINTEL™, SalTHIRA™ and SalOPS™</summary>
        <div class="grid two-col">${cards.slice(0,3).join('')}</div></details>
      <section class="card"><h2>Release checks</h2>
        <p>${esc(readiness.status)}. A source, draft, scan result, or completed checklist alone does not issue a report.</p>
        ${blockers?`<ul>${blockers}</ul>`:'<p>No automated blockers are listed. Marc must still inspect exact rendered pages and make the separate human issue decision.</p>'}
        <p>${comparisonText}</p>${reconcileForm}${issuedText}${issueForm}
      </section>`;
  }
  bindLevel1aWixTransfer();
  const picker=$('#level1a-staff-assessment');
  picker.onchange=()=>{
    activeAssessmentId=Number(picker.value);
    localStorage.setItem('salus_assessment_id',String(activeAssessmentId));
    level1aStaffView();
  };
  document.querySelectorAll('[data-refresh-staff]').forEach(button=>button.onclick=()=>level1aStaffView());
  document.querySelectorAll('[data-finalize-scan]').forEach(button=>button.onclick=async()=>{
    const message=$('#level1a-staff-message');
    button.disabled=true;
    try{
      await api(`/api/level1a-report-scans/${Number(button.dataset.finalizeScan)}/finalize-draft`,{method:'POST'});
      await level1aStaffView();
    }catch(exc){message.textContent=`The cleared draft was not registered: ${exc.message}`;button.disabled=false;}
  });
  document.querySelectorAll('[data-finalize-qa]').forEach(button=>button.onclick=async()=>{
    const message=$('#level1a-staff-message');
    button.disabled=true;
    try{
      await api(`/api/level1a-reports/${Number(button.dataset.reportId)}/qa-scans/${Number(button.dataset.finalizeQa)}/finalize`,{method:'POST'});
      await level1aStaffView();
    }catch(exc){message.textContent=`The cleared page evidence was not registered: ${exc.message}`;button.disabled=false;}
  });
  document.querySelectorAll('.level1a-staff-draft').forEach(form=>form.onsubmit=async event=>{
    event.preventDefault();
    const message=$('#level1a-staff-message');
    const button=form.querySelector('button[type="submit"]');
    const body=new FormData(form);
    const product=form.dataset.product;
    button.disabled=true;
    try{
      const result=await level1aStaffMultipart(
        `/api/assessments/${selected.id}/level1a-reports/${product}/draft-scans`,body);
      await level1aStaffView();
      $('#level1a-staff-message').textContent=`${product} Word file is ${result.scan_status}. Register it only after an exact Clean result.`;
    }catch(exc){message.textContent=`The Word file was not staged: ${exc.message}`;button.disabled=false;}
  });
  document.querySelectorAll('.level1a-staff-qa').forEach(form=>form.onsubmit=async event=>{
    event.preventDefault();
    const message=$('#level1a-staff-message');
    const button=form.querySelector('button[type="submit"]');
    const reportId=Number(form.dataset.reportId);
    button.disabled=true;
    try{
      await level1aStaffMultipart(`/api/level1a-reports/${reportId}/qa-scans`,new FormData(form));
      await level1aStaffView();
      $('#level1a-staff-message').textContent='Page-review evidence is held pending exact archive and PDF screening.';
    }catch(exc){message.textContent=`Page-review evidence was not staged: ${exc.message}`;button.disabled=false;}
  });
  document.querySelectorAll('.level1a-staff-matrix').forEach(form=>form.onsubmit=async event=>{
    event.preventDefault();
    const message=$('#level1a-staff-message'),button=form.querySelector('button[type="submit"]');
    const checks={};
    LEVEL1A_CONFORMANCE_CHECKS.forEach(([id])=>{
      const group=form.querySelector(`[data-check="${id}"]`);
      checks[id]={status:group.querySelector('[name="status"]').value,
        reason:group.querySelector('[name="reason"]').value.trim()};
    });
    button.disabled=true;
    try{
      const result=await api(`/api/level1a-reports/${Number(form.dataset.reportId)}/conformance`,
        {method:'POST',body:JSON.stringify({content_sha256:form.dataset.reportSha,
          checks,summary:form.querySelector('[name="summary"]').value.trim()})});
      await level1aStaffView();
      $('#level1a-staff-message').textContent=`Charter checks recorded as ${result.status}. This did not issue a report.`;
    }catch(exc){message.textContent=`Charter checks were not recorded: ${exc.message}`;button.disabled=false;}
  });
  document.querySelectorAll('.level1a-staff-review').forEach(form=>form.onsubmit=async event=>{
    event.preventDefault();
    const message=$('#level1a-staff-message'),button=form.querySelector('button[type="submit"]');
    const checks=Object.fromEntries(LEVEL1A_PAGE_CHECKS.map(([id])=>
      [id,form.querySelector(`[name="${id}"]`).checked]));
    const payload={evidence_id:Number(form.dataset.evidenceId),
      decision:form.querySelector('[name="decision"]').value,
      review_mode:form.querySelector('[name="review_mode"]').value,
      checks,qualification_basis:form.querySelector('[name="qualification_basis"]').value.trim(),
      review_note:form.querySelector('[name="review_note"]').value.trim()};
    button.disabled=true;
    try{
      const result=await api(`/api/level1a-reports/${Number(form.dataset.reportId)}/qa-reviews`,
        {method:'POST',body:JSON.stringify(payload)});
      await level1aStaffView();
      $('#level1a-staff-message').textContent=`Human review recorded as ${result.decision}. This did not issue a report.`;
    }catch(exc){message.textContent=`Human review was not recorded: ${exc.message}`;button.disabled=false;}
  });
  const reconcile=$('#level1a-staff-reconcile');
  if(reconcile) reconcile.onsubmit=async event=>{
    event.preventDefault();
    const message=$('#level1a-staff-message'),button=reconcile.querySelector('button[type="submit"]');
    const sources={};
    LEVEL1A_STAFF_PRODUCTS.filter(([key])=>key!=='SalCAPA').forEach(([key])=>{
      const report=workspace.products[key].report,group=reconcile.querySelector(`[data-source="${key}"]`);
      sources[key]={report_id:Number(report.id),content_sha256:report.content_sha256,
        alignment:group.querySelector('[name="alignment"]').value,
        explanation:group.querySelector('[name="explanation"]').value.trim()};
    });
    const payload={salcapa_sha256:workspace.products.SalCAPA.report.content_sha256,
      sources,summary:reconcile.querySelector('[name="summary"]').value.trim()};
    button.disabled=true;
    try{
      const result=await api(`/api/level1a-reports/${Number(workspace.products.SalCAPA.report.id)}/source-reconciliation`,
        {method:'POST',body:JSON.stringify(payload)});
      await level1aStaffView();
      $('#level1a-staff-message').textContent=`Source comparison recorded as ${result.status}. This did not issue a report.`;
    }catch(exc){message.textContent=`Source comparison was not recorded: ${exc.message}`;button.disabled=false;}
  };
  const issue=$('#level1a-staff-issue');
  if(issue) issue.onsubmit=async event=>{
    event.preventDefault();
    const message=$('#level1a-staff-message'),button=issue.querySelector('button[type="submit"]');
    if(!issue.querySelector('[name="confirm"]').checked) return;
    const reportIds=Object.fromEntries(LEVEL1A_STAFF_PRODUCTS.map(([key])=>
      [key,Number(workspace.products[key].report.id)]));
    button.disabled=true;
    try{
      const result=await api(`/api/assessments/${Number(workspace.assessment_id)}/level1a-report-issues`,
        {method:'POST',body:JSON.stringify({report_ids:reportIds,
          recipient_user_id:Number(workspace.buyer_user_id),
          issue_basis:issue.querySelector('[name="issue_basis"]').value.trim(),
          confirm_qualified_release:true})});
      await level1aStaffView();
      $('#level1a-staff-message').textContent=`Integrated SalCAPA report ${result.id} issued to the named buyer. Delivery and acknowledgment remain to verify.`;
    }catch(exc){message.textContent=`Reports were not issued: ${exc.message}`;button.disabled=false;}
  };
}
