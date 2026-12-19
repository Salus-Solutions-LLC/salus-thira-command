const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');

const script=fs.readFileSync(path.join(__dirname,'../static/level1a-staff.js'),'utf8');
const products=Object.fromEntries(['SalINTEL','SalTHIRA','SalOPS','SalCAPA'].map((key,index)=>
  [key,{report:{id:index+10,version_no:1,status:'Draft',content_sha256:'a'.repeat(64)},
    draft_scan:null,qa_archive_scan:null,qa_pdf_scan:null,qa_evidence:null,
    conformance:null,review:null}]));
const workspace={order_id:10,assessment_id:7,buyer_user_id:44,
  source_record_sha256:'b'.repeat(64),products,reconciliation:null,issue:null};

async function render({member=false,noAssignment=false,blockers=[],withQa=false,qaCleared=false,conformanceStatus=null,priorIssue=false,issuedReports=false,scanStatus=null,newerScan=false,integratedScanStatus=null}={}){
  const content={innerHTML:''},picker={value:'7',onchange:null};
  const selectedWorkspace=structuredClone(workspace);
  if(withQa) selectedWorkspace.products.SalINTEL.qa_evidence={id:19,archive_sha256:'c'.repeat(64)};
  if(qaCleared){
    selectedWorkspace.products.SalINTEL.qa_archive_scan={id:41,status:'Cleared'};
    selectedWorkspace.products.SalINTEL.qa_pdf_scan={id:42,status:'Cleared'};
  }
  if(conformanceStatus) selectedWorkspace.products.SalINTEL.conformance={status:conformanceStatus};
  if(scanStatus) selectedWorkspace.products.SalOPS.draft_scan={id:31,status:scanStatus,
    content_sha256:newerScan?'e'.repeat(64):'a'.repeat(64)};
  if(integratedScanStatus) selectedWorkspace.products.SalCAPA.draft_scan={id:32,status:integratedScanStatus,
    content_sha256:'e'.repeat(64)};
  if(priorIssue) selectedWorkspace.issue={id:3,record_sha256:'d'.repeat(64)};
  if(issuedReports) Object.values(selectedWorkspace.products).forEach(item=>item.report.status='Issued');
  const context={
    currentRole:member?'Client Executive':'System Administrator',
    systemMode:{auth_mode:'oidc'},
    accessState:{username:'old-staff@example.test'},
    activeAssessmentId:7,
    isProtectedMember:()=>member,
    $:selector=>selector==='#content'?content:picker,
    document:{querySelectorAll:()=>[]},
    localStorage:{setItem:()=>{}},
    esc:value=>String(value??''),
    api:async url=>url==='/api/level1a/staff/assessments'?(noAssignment?[]:[{id:7,name:'Fictional Cedar Site'}]):
      url.endsWith('/level1a-report-workspace')?selectedWorkspace:
      {status:blockers.length?'Blocked':'Technically ready for named human issue',blockers}
  };
  vm.runInNewContext(script,context);
  await context.level1aStaffView();
  return content.innerHTML;
}

async function main(){
  const blocked=await render({blockers:['SalOPS: qualified human review missing']});
  assert.match(blocked,/What decision should this assessment support/);
  assert.match(blocked,/Challenge both the concern and the proposed remedy/);
  const guide=blocked.match(/<details class="card" data-decision-guide="staff">([\s\S]*?)<\/details>/)[1];
  for(const name of Object.keys(products)) assert.ok(guide.includes(name+'™'));
  assert.doesNotMatch(guide,/<(?:input|button|form|a |textarea)|onclick=|href=/i);
  assert.match(blocked,/qualified human review missing/);
  assert.match(blocked,/Wix paid-order file transfer/);
  assert.match(blocked,/Verify paid order and create one-file link/);
  assert.match(blocked,/Check screening/);
  assert.match(blocked,/1\. Stage Word draft for screening/);
  assert.match(blocked,/5\. Separate issue decision/);
  assert.match(blocked,/Version, screening, and review details/);
  assert.match(blocked,/Current integrated Word:<\/strong> version 1 · SHA-256/);
  assert.match(blocked,/Page-review archive:<\/strong> not staged/);
  assert.ok(blocked.indexOf('SalCAPA™ report progress')<blocked.indexOf('SalINTEL™ report progress'));
  assert.doesNotMatch(blocked,/id="level1a-staff-issue"/);
  const ready=await render();
  assert.match(ready,/id="level1a-staff-issue"/);
  assert.match(ready,/Marc's separate report issue decision/);
  assert.doesNotMatch(ready,/class="level1a-staff-review"/);
  const withQa=await render({withQa:true});
  assert.match(withQa,/Single-operator review requires the protected staff identity/);
  const qaReady=await render({qaCleared:true});
  assert.match(qaReady,/Add page-review evidence<\/strong><span class="level1a-step-status">Ready/);
  const charterOpen=await render({withQa:true,conformanceStatus:'Open'});
  assert.doesNotMatch(charterOpen,/Record Charter and human review<\/strong><span class="level1a-step-status">Recorded/);
  const pending=await render({scanStatus:'Pending',newerScan:true});
  assert.match(pending,/Waiting for newer file/);
  assert.match(pending,/In progress/);
  assert.doesNotMatch(pending,/data-finalize-scan="31"/);
  const pendingIntegrated=await render({integratedScanStatus:'Pending'});
  assert.match(pendingIntegrated,/Next:<\/strong> Wait for Word screening to finish/);
  const clearedIntegrated=await render({integratedScanStatus:'Cleared'});
  assert.match(clearedIntegrated,/Next:<\/strong> Register the cleared integrated Word draft/);
  const heldIntegrated=await render({integratedScanStatus:'Held'});
  assert.match(heldIntegrated,/Next:<\/strong> Investigate the held Word draft/);
  const cleared=await render({scanStatus:'Cleared',newerScan:true});
  assert.match(cleared,/data-finalize-scan="31"/);
  assert.match(cleared,/Register cleared Word draft/);
  const successor=await render({priorIssue:true});
  assert.match(successor,/What outcome still needs verification/);
  assert.match(successor,/Latest issued packet/);
  assert.match(successor,/id="level1a-staff-issue"/);
  const priorVersions=await render({issuedReports:true,blockers:['Current report versions are issued']});
  assert.match(priorVersions,/Stage revised Word draft for screening/);
  assert.doesNotMatch(priorVersions,/id="level1a-staff-issue"/);
  const buyer=await render({member:true});
  assert.doesNotMatch(buyer,/data-decision-guide/);
  assert.match(buyer,/limited to assigned Salus staff/);
  assert.doesNotMatch(buyer,/id="level1a-staff-issue"/);
  assert.doesNotMatch(buyer,/id="level1a-wix-transfer"/);
  const wrongAccount=await render({noAssignment:true});
  assert.doesNotMatch(wrongAccount,/data-decision-guide/);
  assert.match(wrongAccount,/Signed in as old-staff@example\.test/);
  assert.match(wrongAccount,/id="level1a-wix-transfer"/);
  assert.match(wrongAccount,/\/api\/auth\/oidc\/start\?choose=1/);
  process.stdout.write('Level 1A staff UI gates passed.\n');
}
main().catch(error=>{console.error(error);process.exitCode=1});
