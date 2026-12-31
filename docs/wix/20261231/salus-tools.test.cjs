'use strict'
// Compare only public, versioned Wix sources. All unlisted text, behavior, destinations,
// form handling, diagrams, narration and service terms must remain byte-for-byte intact.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const { Script } = require('node:vm')
const read = name=>fs.readFileSync(path.join(__dirname,name),'utf8').replace(/\r/g,'').trimEnd()
const changes = [
  { prev:'home-content-r16.html', next:'home-content-r17.html', spans:[
    [4109,138,"Tell us what you need to decide. Our advisers can help you choose a single tool or combine several to meet your needs."],
    [5438,26,"SalCAPA™ physical security consulting"],
    [5472,161,"Salus advisers assess threats to your people and facilities and recommend safeguards. Sign in to track your decisions and actions. Your role controls access."]
  ] },
  { prev:'home-sections-r7.html', next:'home-sections-r8.html', spans:[
    [2025,217,"In a drill, 12 contractors have yet to confirm an alert. SalINTEL™ checks who received it. SalTHIRA™ assesses the risk. SalOPS™ tests a revised plan. SalCAPA™ tracks the fix and the result. Your role controls access."],
    [3992,40,"Physical Security Consulting"],
    [4063,156,"Salus Solutions provides SalCAPA™ physical security consulting. We review safeguards and recommend priorities. Collect · Analyze · Prioritize · Act."]
  ] },
  { prev:'process-graphic-r2.html', next:'process-graphic-r3.html', spans:[
    [9164,16,"'Your priorities'"],
    [9266,49,"'Review safeguards and decide what to fix first.'"],
    [9511,230,"SalCAPA™ stands for Collect · Analyze · Prioritize · Act. Your Salus adviser helps you choose safeguards for your people and facilities. Use the dashboard to record who will make each change, when it is due and how you will check the result."]
  ] },
  { prev:'display-and-navigation-controls-r15.html', next:'display-and-navigation-controls-r16.html', spans:[
    [8545,204,"SalINTEL™ checks the facts, SalTHIRA™ weighs the risk and SalOPS™ puts your plan to the test. With SalCAPA™, you track who owns each change, when it is due and what the next exercise shows."],
    [10372,71,"Protected Members can sign in to review their work with Salus."]
  ] },
  { prev:'../20261228/exercise.html', next:'exercise-r10.html', spans:[
    [8356,29,"How do the four tools work together?"],
    [8393,328,"Salus Solutions designed and built four tools for different security needs. Use any one as a standalone product or put them to work as a team.</p><p>In this drill, risk and compliance managers need proof that everyone received a warning. Operations needs a way to reach the setup crew during a power failure. Through SalCAPA™ physical security consulting, Salus helps both teams assign the work, train staff and test the fix."],
    [11669,151,"SalINTEL™ checks who received the warning. SalTHIRA™ identifies threats and hazards, assesses who could be harmed and what could be disrupted, and helps you decide which risks to address first. SalOPS™ rehearses the revised plan with your staff. "],
    [11901,21,"Explore the six SalTHIRA™ steps"]
  ] },
  { prev:'../20261229/published/service-decisions-and-operational-evidence-r6.html', next:'service-decisions-and-operational-evidence-r7.html', spans:[
    [5699,179,"In a drill, 12 contractors have yet to confirm an alert. SalINTEL™ checks who heard it. SalTHIRA™ assesses the risk. SalOPS™ trains shift leads and tests the revised plan. SalCAPA™ records who owns the fix and what the retest shows."],
    [5893,41,"Who missed the warning?"],
    [5937,161,"In a drill, 12 contractors never confirm receipt of an alert. Your Salus adviser finds two separate rosters. With SalCAPA™, you assign a shift lead to reconcile them and check the next drill against the full list."],
    [6621,146,"A new shift takes over during an outage. With SalOPS™, Salus helps both teams practice the handoff. Use the Common Operating Picture to review approved assignments. Ask the incoming supervisor to confirm who is taking each task."]
  ] },
  { prev:'visitor-minimal-r8.html', next:'visitor-minimal-r9.html', spans:[
    [9499,151,"Salus Solutions designed and built four tools, each with a distinct purpose. Use any one as a standalone product or bring them together as a team to solve a security problem."]
  ] },
  { prev:'../20261230/discovery-introduction-r8.html', next:'discovery-introduction-r9.html', spans:[
    [151,247,"Salus Solutions provides SalCAPA™ physical security consulting. We assess threats to people and facilities and recommend safeguards. We built SalCAPA™ to work on its own or connect all four tools. Collect · Analyze · Prioritize · Act."],
    [426,174,"Salus Solutions built SalINTEL™ for protective intelligence. Our analysts check sources and separate facts from assumptions. Use SalINTEL™ on its own or to inform a SalTHIRA™ assessment."],
    [628,214,"Salus Solutions built SalTHIRA™ for threat and hazard identification and risk assessment. We use six steps to assess vulnerabilities, consequences and capabilities, then rank risks. Use the results on their own or to guide SalOPS™ planning."],
    [866,184,"Salus Solutions built SalOPS™ to plan and carry out protective operations. We train staff, run exercises and check results. Use SalOPS™ on its own or bring the results into a SalCAPA™ review."]
  ] }
]
const pairs = changes.map(({prev,next,spans})=>{
  const first = read(prev)
  const current = read(next)
  const digest = fragments=>fragments.join('\n')
  let cursor = 0
  let rebuilt = ''
  for(const [pos,count,replacement] of spans){
    assert(pos>=cursor && count>0 && pos+count<=first.length,next)
    assert(!/[<>]/.test(replacement.replace('</p><p>','')),next)
    assert(!/[<>]/.test(first.slice(pos,pos+count)),next)
    rebuilt+=first.slice(cursor,pos)+replacement
    cursor=pos+count
  }
  rebuilt+=first.slice(cursor)
  assert(rebuilt===current,next+' contains other changes')
  assert(current.length<=15000,next+' is too long')
  const scripts = [...current.matchAll(/<script>([\s\S]*?)<\/script>/g)]
  assert.equal(scripts.length,1)
  new Script(scripts[0][1],{filename:next})
  assert(!/SalCAPA™ is (?:your|the shared) dashboard|\bSal(?:CAPA|THIRA|INTEL|OPS)®/i.test(current),next)
  return {current,first,description:digest(spans.map(a=>a[2])),next}
})
const [home,approach,method,operations,exercise,examples,overview,tools] = pairs.map(v=>v.description)
for(const copy of [exercise,overview]){
  assert.match(copy,/Salus Solutions designed and built four tools/)
  assert.match(copy,/standalone product/)
  assert.match(copy,/\bteam\b/)
}
for(const copy of [home,approach,exercise,tools]){
  assert.match(copy,/SalCAPA™ physical security consulting/)
}
assert.match(method,/Collect · Analyze · Prioritize · Act/)
assert.match(method,/choose safeguards/)
assert.match(exercise,/compliance managers.*Operations.*train.*test/)
assert.match(exercise,/SalINTEL™ checks.*SalTHIRA™ identifies.*SalOPS™ rehearses/)
assert.match(operations,/SalINTEL™.*SalTHIRA™.*SalOPS™.*SalCAPA™/)
assert.match(examples,/Common Operating Picture.*approved assignments/)
assert.match(approach,/SalINTEL™ checks.*SalTHIRA™ assesses.*SalOPS™ tests.*SalCAPA™ tracks/)
assert.match(examples,/12 contractors.*SalINTEL™.*SalTHIRA™.*SalOPS™.*SalCAPA™/)
const [a,i,t,o] = tools.split('\n')
assert.match(a,/Salus Solutions provides SalCAPA™ physical security consulting.*assess threats to people and facilities.*recommend safeguards.*built SalCAPA™.*on its own.*connect all four.*Collect · Analyze · Prioritize · Act/)
assert.match(i,/Salus Solutions built SalINTEL™ for protective intelligence.*check sources.*own.*SalTHIRA™/)
assert.match(t,/Salus Solutions built SalTHIRA™ for threat and hazard identification and risk assessment.*six steps.*vulnerabilities.*consequences.*capabilities.*own.*SalOPS™/)
assert.match(o,/Salus Solutions built SalOPS™.*protective operations.*train staff.*exercises.*own.*SalCAPA™/)
assert.match(pairs[0].current,/\$1,495 Level 1A Assessment includes one integrated SalCAPA™ report after qualified review and issue/)
assert.match(pairs[0].current,/SalINTEL™, SalTHIRA™, and SalOPS™ remain internal analytical records/)
assert.equal(new Set(pairs.map(e=>e.next)).size,8)
if(require.main===module)console.log('Verified all eight templates, service descriptions, product roles and Level 1A scope.')
module.exports = pairs
