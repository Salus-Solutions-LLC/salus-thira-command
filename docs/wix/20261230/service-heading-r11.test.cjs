const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
process.chdir(__dirname)
const html=fs.readFileSync('service-heading-r11.html','utf8').replace(/\r/g,'').trim()
assert.ok(Buffer.byteLength(html)<15000)
new vm.Script(html.slice(8,-9))
const data=JSON.parse(html.split('\n').find(x=>x.includes('],services=[[')).split('services=')[1])
assert.equal(data.length,25)
const parent=fs.readFileSync(fs.existsSync('service-heading-r10b.html')?'service-heading-r10b.html':'../20261229/service-heading-r10b.html','utf8').replace(/\r/g,'').trim()
const digest=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
assert.equal(digest(parent),'63212f7e28bef6080a764b780f9abacf75f001349d22a60edbed5cbaf82cfb9a')
assert.equal(digest(html),'510e8c3727d08e1417e82ccbc57be17494b27f33b985aa2cd01113cefff339d9')
const prior=JSON.parse(parent.split('\n').find(x=>x.includes('],services=[[')).split('services=')[1])
assert.deepEqual(html.split('],services=')[0],parent.split('],services=')[0])
assert.equal(data.filter(r=>r.length===4).length,10)
assert(data.every(r=>r.length===3||r.length===4))
assert.deepEqual(data.map(([slug,name,...copy])=>[slug,name,copy.join(' ')]),prior)
const draw=html.slice(html.indexOf("let a=d.querySelector('p')"),html.indexOf("d.querySelector('summary').textContent='How to test your plan'"))
assert.ok(draw.includes("if(r[3])"))
for(const r of data){
  const list=[],p={after:s=>list.splice(1,0,s)},d={querySelector:q=>q==='p'?p:null}
  list.push(p)
  vm.runInNewContext(draw,{d,r,add:(root,tag,textContent)=>{assert(root===d&&tag==='p');return {textContent}}})
  assert.deepEqual(list.map(x=>x.textContent),r.slice(2))
}
console.log('25 services kept their names, wording and order. Ten second examples have their own paragraph. Profile data unchanged.')
const source=html.slice(html.indexOf('let undo'),html.indexOf('function sync(){'))
function tag(){const attr={};return {getAttribute:k=>attr[k]??null,setAttribute:(k,v)=>attr[k]=String(v),removeAttribute:k=>delete attr[k]}}
let count=0
for(const [slug,name] of data){
 for(const old of [name,'Other section','Training and Exercise','Airport OPS','Transport and Med Care']){
  const h={...tag(),offsetHeight:30,dataset:{serviceHeading:name}},node={data:old,isConnected:true},a=tag()
  const prior=old==='Other section'?'3':null
  if(prior)a.setAttribute('aria-level',prior)
  let native=null
  const env={document:{querySelector:q=>q==='#ss31'?{shadowRoot:{querySelector:()=>h}}:native,createTreeWalker:()=>({nextNode:()=>node})}}
  vm.runInNewContext(source,env)
  env.rank();assert.equal(h.getAttribute('aria-level'),'1')
  native=a;env.rank();env.rank();assert.equal(a.getAttribute('aria-level'),'2')
  assert.equal(node.data,prior?old:'Service details')
  h.offsetHeight=0;env.rank()
  assert.equal(node.data,old);assert.equal(a.getAttribute('aria-level'),prior)
  h.offsetHeight=40;env.rank();native=null;env.rank()
  assert.equal(node.data,old);assert.equal(a.getAttribute('aria-level'),prior)
  count++
 }
}
console.log(count,'title restoration cases passed')