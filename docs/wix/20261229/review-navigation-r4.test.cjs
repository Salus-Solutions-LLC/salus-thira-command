// Offline Services copy and navigation checks. No connections or form submission.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8').replace(/\r/g,'').trim()
const previous=read('review-navigation-r3.html')
const source=read('review-navigation-r4.html')
new Function(source.slice(8,-9))
const start=source.indexOf('const serviceCopy29='),end=source.indexOf('function sync(){')
assert(start>0 && end>start)
const begin=source.indexOf("const offerCopy29=")
assert(begin>start&&begin<end)
assert.equal((source.slice(0,begin)+source.slice(end)).replace('\n offerTerms29()','').replace("fee covers one site or function.","fee covers one agreed scope."),previous)
const api=source.slice(start,end)
const test=new Function('document','route',api+';return {run:serviceIntro29,copy:serviceCopy29}')
let nodes=[],url='/services'
const body={querySelectorAll:selector=>nodes.filter(x=>x.selector===selector)}
const {run,copy}=test({querySelector:()=>body},()=>url)
nodes=copy.map(([selector,old])=>{
 const n={nodeType:3,isConnected:true,data:' '+old+' '}
 return {selector,childNodes:[n],querySelector:()=>null,get textContent(){return n.data}}
})
const content=()=>nodes.map(el=>el.textContent.trim())
const original=content()
const last=nodes.pop()
run()
assert.deepEqual(content(),original.slice(0,-1))
nodes.push(last)
last.querySelector=()=>({})
run()
assert.deepEqual(content(),original)
last.querySelector=()=>null
nodes.push(last)
run()
assert.deepEqual(content().slice(0,4),original)
nodes.pop()
run()
run()
assert.deepEqual(content(),copy.map(x=>x[2]))
assert.ok(content()[2].includes('$1,495'))
url='/other'
run()
assert.deepEqual(content(),original)
url='/services'
run()
last.childNodes[0].data='Independent edit'
url='/other'
run()
assert.deepEqual(content(),original.slice(0,3).concat('Independent edit'))
console.log('Original navigation unchanged. Exact scope, partial content, protected descendants, duplicates, restoration and independent edits passed.')

const runOffer=new Function("document","route",api+";return {run:offerTerms29,words:offerCopy29}")
let current=[]
const section={querySelectorAll:()=>current}
const fixture=runOffer({querySelector:()=>section},()=>url)
for(const [key,rules] of Object.entries(fixture.words)){
 url=key
 const node=pair=>({childNodes:[{nodeType:3,data:' '+pair[0]+' ',isConnected:true}],querySelector:()=>null})
 current=rules.map(node)
 const words=()=>current.map(n=>n.childNodes[0].data.trim())
 const initial=words()
 const last=current.at(-1)
 last.querySelector=()=>({})
 fixture.run()
 assert.deepEqual(words(),initial)
 last.querySelector=()=>null
 current.push(node(rules[0]))
 fixture.run()
 current.pop()
 assert.deepEqual(words(),initial)
 fixture.run()
 fixture.run()
 assert.deepEqual(words(),rules.map(r=>r[1]))
 assert.ok(words().join(" ").includes('$1,495'))
 assert.ok(!words().join(" ").includes('Level 1 package'))
 url='/unrelated'
 fixture.run()
 assert.deepEqual(words(),initial)
 url=key
 fixture.run()
 last.childNodes[0].data='Separate edit'
 url='/other'
 fixture.run()
 assert.equal(words().at(-1),'Separate edit')
}
console.log('Home and Advisor restoration and exclusions passed.')
