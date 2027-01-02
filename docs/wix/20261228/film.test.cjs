const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(require('node:path').join(__dirname,'film.html'),'utf8');
const expected='Non-disclosure and anonymity are critical components to our operations, thus photographs and images may be real or generated.';
const paths=Object.keys(JSON.parse(html.match(/const routes=(\{[^\n]+\})/)[1]));
assert.equal(paths.length,46);
const more=["/team","/about","/deepdiveintosalus","/contact","/apply-now","/apply-now/partnerwithsalus","/opportunities","/discoverylibrary-old","/protection-advisor","/search","/courses","/groups","/legal","/privacy-notice","/observationreport","/observation-report"];
assert.deepEqual(JSON.parse(html.match(/const footerPages=(.*)/)[1]),more);
paths.push(...more,'/team/example-person',"/team/-example-'alias'",'/team/example-ph.d.','/team/example-%27initials%27');
assert.equal(html.split(expected).length,2);
const code=new vm.Script(html.trim().slice(8,-9));
function verify(path,custom,search=''){
 let notices=[],frame;
 const slot={append(el){notices.push(el)}};
 const ft={...slot,querySelector(q){return q===':scope>.inner'&&custom?slot:q==='.salusSceneNotice'?notices[0]:null}};
 const w={dataset:{sceneError:path},querySelector:q=>q==='footer.foot'&&custom?ft:null,querySelectorAll:()=>[]};
 const doc={body:{},createElement:()=>({style:{}}),querySelectorAll:()=>[],querySelector(q){if(q==='#salus-public-site')return {shadowRoot:{querySelector:()=>w}};if(q==='#SITE_FOOTER')return ft}};
 let sync;
 code.runInNewContext({location:{hostname:'www.salus.solutions',pathname:path,search},document:doc,MutationObserver:class{constructor(fn){sync=fn}observe(){}},requestAnimationFrame(fn){frame=fn;return 1},URLSearchParams,addEventListener(){}});
 frame();sync();frame();
 assert.equal(notices.length,search||!paths.includes(path)?0:1);
 if(notices.length)assert.equal(notices[0].textContent,expected);
}
for(const path of paths){verify(path,true);verify(path,false);verify(path,true,'?view=full')}
for(const p of ['/not-a-scene','/team/example/settings','/payments','/members','/level-1a-paid-intake'])verify(p,true);
console.log('46 scene routes, 16 more public routes and four team profile formats in both footer layouts, original exclusions, exact text and duplicate protection passed.');
