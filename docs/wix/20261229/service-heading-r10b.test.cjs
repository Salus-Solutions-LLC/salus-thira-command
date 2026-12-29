const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
process.chdir(__dirname)
const html=fs.readFileSync('service-heading-r10b.html','utf8').replace(/\r/g,'').trim()
assert.ok(Buffer.byteLength(html)<15000)
new vm.Script(html.slice(8,-9))
const data=JSON.parse(html.split('\n').find(x=>x.includes('],services=[[')).split('services=')[1])
assert.equal(data.length,25)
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
