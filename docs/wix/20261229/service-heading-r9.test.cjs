// Offline regression check for the Wix service heading across content and viewport changes.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict')
const source=fs.readFileSync(path.join(__dirname,'service-heading-r9.html'),'utf8').replace(/\r/g,'').trim()
assert.ok(Buffer.byteLength(source)<15000)
new vm.Script(source.slice(8,-9))
const list=JSON.parse(source.split('\n').find(l=>l.includes('],services=[[')).split('services=')[1])
assert.equal(list.length,25)
const code=source.slice(source.indexOf('function rank(){'),source.indexOf('function sync(){'))
let checks=0
for(const [slug,title] of list){
 const attrs={}, heading={dataset:{serviceHeading:title},textContent:title,
   setAttribute(k,v){attrs[k]=v},removeAttribute(k){delete attrs[k]}}
 const h1={textContent:title,getClientRects:()=>[{}]}
 const env={innerWidth:390,getComputedStyle:()=>({visibility:'visible'}),
 document:{querySelector:()=>({shadowRoot:{querySelector:()=>heading}}),querySelectorAll:()=>[]}}
 const rank=vm.runInNewContext(code+';rank',env)
 function verify(level,label){
  rank()
  assert.equal(attrs['aria-level'],level,slug)
  assert.equal(attrs['aria-label'],label,slug)
  checks++
 }
 heading.textContent='Who makes the decision?'
 verify('1',title+' — Who makes the decision?')
 heading.textContent='  '+title+' '
 verify('1',undefined)
 heading.textContent=''
 verify('1',title)
 heading.textContent=title
 env.document.querySelectorAll=()=>[h1]
 verify(undefined,undefined)
 env.document.querySelectorAll=()=>[]
 env.innerWidth=1366
 verify('1',undefined)
 env.document.querySelectorAll=()=>[h1]
 verify(undefined,undefined)
 env.getComputedStyle=()=>({visibility:'hidden'})
 verify('1',undefined)
 env.getComputedStyle=()=>({visibility:'visible'})
 verify(undefined,undefined)
 env.document.querySelectorAll=()=>[]
 env.innerWidth=320
 verify('1',undefined)
}
console.log(checks,'heading state checks passed')
