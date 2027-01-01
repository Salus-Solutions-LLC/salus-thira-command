// Run node tests/discovery-request-scope.cjs [chromium|firefox|webkit].
// Fictional requests only. The API is in memory and the browser has no network.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const browserName = process.argv[2] || "chromium";
assert(["chromium", "firefox", "webkit"].includes(browserName));
const engine = require("playwright")[browserName];
const asset = name => path.join(__dirname, "..", "static", name);
const markup = fs.readFileSync(asset("index.html"), "utf8");
for (const ext of ["js", "css"]) assert(markup.includes("discovery-manager." + ext + "?v=flywheel4"));
for(const asset of ["flywheel-episode.js","flywheel-recorder.css"]) assert(markup.includes("/static/"+asset+"?v=2"));
assert(markup.includes("/static/flywheel-team.js?v=1"));
const styles = [...markup.matchAll(/<link rel="stylesheet" href="\/static\/([\w.-]+\.css)/g)]
  .map(m => m[1]).filter(name => fs.existsSync(asset(name)));
assert(styles.includes("discovery-manager.css"));

async function check(browser, width) {
  const context = await browser.newContext({viewport:{width,height:850}, offline:true,
    reducedMotion:"reduce", serviceWorkers:"block", acceptDownloads:false});
  const page = await context.newPage();
  page.setDefaultTimeout(3500);
  const network=[], errors=[];
  page.on("pageerror", err => errors.push(err.message));
  await page.route("**/*", route => {network.push(route.request().resourceType());return route.abort()});
  try {
    await page.setContent('<!doctype html><html lang="en"><head><title>Practice</title></head><body><main style="margin:0 auto;padding:12px;max-width:1170px;box-sizing:border-box"><section id="content"></section></main></body></html>');
    for (const name of styles) await page.addStyleTag({path:asset(name)});
    await page.evaluate(()=>{
      window.esc = v => {const el=document.createElement("span");el.textContent=v;return el.innerHTML};
      window.currentView="discovery";
      window.currentRole="System Administrator";
      window.accessState={role:currentRole,auth_mode:"oidc",clearance:"Highly Sensitive"};
      window.isProtectedMember=()=>false;
      window.prompts=[];
      window.confirm=msg=>{prompts.push(msg);return !!window.acceptDecision};
      window.posts=[];
      window.syncs=0;
      window.api=async(url,opt={})=>{
        if(url==="/api/admin/discovery"&&!opt.method)
          return {topics:[],board_requests_enabled:true,campaign_enabled:false};
        if(url.endsWith("/sync")&&opt.method==="POST"){
          syncs++;
          const one={topic:"example",title:"Example discussion",requests:[{member:"sample-one",ticket:"single"}]};
          const shared={topic:"all-topics",title:"Discovery Library · Request for all topics",
            requests:[{member:"sample-00000000-1111-2222-3333-444444444444",ticket:"shared"}]};
          const boards=window.single?[one]:[shared,one,{topic:"example-two",title:"Second example",requests:[]}];
          if(window.partial)boards[2].requests=null;
          return {boards,expected:boards.length,review:!window.readOnly,checked:1798807200};
        }
        if(url.endsWith("/decide")&&opt.method==="POST"){
          const body=JSON.parse(opt.body);
          posts.push(body);
          return {status:body.decision==="approve"?"APPROVED":"REJECTED",topic:body.topic,
            coverage:window.incomplete?{verified:1,unconfirmed:["example"]}:{verified:2,unconfirmed:[]}};
        }
        throw Error("Unexpected browser action");
      };
    });
    await page.addScriptTag({path:asset("discovery-manager.js")});
    await page.evaluate(()=>SalusDiscovery.open());
    const action = key => page.locator('[data-dl="'+key+'"]');
    const text = () => page.locator("#dl-boards").innerText();
    const noPost = () => page.evaluate(()=>posts.length);
    const choose = async key => {await action(key).click();await page.waitForTimeout(25)};
    await action("queue").waitFor();
    assert.match(await text(),/2 pending/);
    await action("queue").focus();
    await page.keyboard.press("Enter");
    assert.equal(await page.evaluate(()=>document.activeElement.dataset.dl),"queue");
    assert.match(await text(),/all current Salus topics/i);
    assert.match(await text(),/one board named/);
    assert.equal(await action("allow:0").innerText(),"Approve all topics");
    assert.equal(await action("allow:1").innerText(),"Approve one topic");
    assert.match(await action("allow:0").getAttribute("aria-label"),/^Approve all topics.*sample-0/);
    assert.match(await action("allow:1").getAttribute("aria-label"),/^Approve one topic.*Example discussion.*sample-one/);
    await action("allow:0").hover();
    const geometry=await page.locator("#dl-boards").evaluate(box=>{
      const elems=[...box.querySelectorAll("button,li,small,strong")];
      return {wide:document.documentElement.scrollWidth>innerWidth+1,
        clipped:elems.filter(el=>{const b=el.getBoundingClientRect();return b.left<0||b.right>innerWidth+1||
          el.clientWidth&&el.clientWidth+1<el.scrollWidth||el.tagName==="BUTTON"&&
          (b.height<44||getComputedStyle(el).textDecorationLine!=="none")}).map(el=>el.textContent)};
    });
    assert.deepEqual(geometry,{wide:false,clipped:[]});
    if(process.env.SALUS_LOCAL_SHOTS==="1")
      await page.locator("#dl-boards").screenshot({path:"request-"+browserName+"-"+width+".jpg",quality:85});
    await choose("allow:0");
    assert.match(await page.evaluate(()=>prompts.at(-1)),/all current Salus discussion boards\?.*invitations\./);
    await choose("allow:1");
    assert.match(await page.evaluate(()=>prompts.at(-1)),/this Salus discussion board only/);
    assert.equal(await noPost(),0);
    await choose("deny:0");
    assert.match(await page.locator("dialog[open]").innerText(),/All current Salus discussion boards/);
    await page.keyboard.press("Escape");
    assert.equal(await noPost(),0);
    await page.evaluate(()=>window.partial=true);
    await choose("sync");
    assert.match(await text(),/Check incomplete/);
    assert.match(await text(),/Refresh to check every topic/);
    assert.equal(await action("allow:0").isDisabled(),true);
    assert.equal(await action("deny:0").isDisabled(),false);
    assert.equal(await noPost(),0);
    await page.evaluate(()=>{window.acceptDecision=true;window.incomplete=true;window.partial=false});
    await choose("sync");
    await choose("allow:0");
    assert.match(await text(),/Access incomplete or unconfirmed/);
    assert.doesNotMatch(await text(),/Access verified for all topics/);
    await page.evaluate(()=>window.incomplete=false);
    await choose("allow:0");
    assert.match(await text(),/Access verified for all topics/);
    await choose("allow:1");
    const saved=await page.evaluate(()=>posts);
    assert.equal(saved.length,3);
    assert(saved.slice(0,2).every(x=>x.all_topics===true&&x.ticket==="shared"&&x.topic==="all-topics"));
    assert(!Object.hasOwn(saved[2],"all_topics")&&saved[2].ticket==="single"&&saved[2].topic==="example");
    await choose("org:hftp");
    const before=await page.evaluate(()=>syncs);
    for(const org of ["hftp","infragard"]){
      await choose("org:"+org);
      await page.evaluate(()=>window.dispatchEvent(new Event("pageshow")));
      assert.equal(await page.locator("#dl-boards").count(),0);
      assert.doesNotMatch(await page.locator("#content").innerText(),/sample-one|sample-0|Approve all topics/);
      assert.equal(await page.evaluate(()=>syncs),before);
    }
    await choose("org:salus");
    assert.equal(await page.evaluate(()=>syncs),before+1);
    assert.equal(await action("queue").getAttribute("aria-expanded"),"false");
    await choose("queue");
    await page.evaluate(()=>window.readOnly=true);
    await choose("sync");
    assert.match(await text(),/Review only/);
    assert.equal(await action("allow:0").count(),0);
    await page.evaluate(()=>{window.readOnly=false;window.single=true});
    await choose("sync");
    assert.doesNotMatch(await text(),/all current Salus boards|Approve all topics/i);
    assert.equal(await action("allow:0").innerText(),"Approve one topic");
    await page.evaluate(()=>{window.currentRole="Visitor";SalusDiscovery.navigation()});
    assert.equal(await page.locator("#dl-boards").count(),0);
    assert.equal(await noPost(),3);
    assert.deepEqual(errors,[]);
    assert.equal(network.filter(x=>!["font","image"].includes(x)).length,0);
    console.log(browserName,width,"passed");
  } finally {await context.close()}
}
(async()=>{
  const browser=await engine.launch(browserName==="chromium"&&process.env.SALUS_TEST_CHROME?
    {executablePath:process.env.SALUS_TEST_CHROME}:{});
  try {for(const width of [320,390,820,1366])await check(browser,width)}
  finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
