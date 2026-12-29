// Offline Services copy and navigation checks. No connections or form submission.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8').replace(/\r/g,'').trim()
const previous=read('review-navigation-r2.html')
const source=read('review-navigation-r3.html')
new Function(source.slice(8,-9))
const start=source.indexOf('const serviceCopy29='),end=source.indexOf('function sync(){')
assert(start>0 && end>start)
assert.equal((source.slice(0,start)+source.slice(end)).replace('\n serviceIntro29()',''),previous)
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
