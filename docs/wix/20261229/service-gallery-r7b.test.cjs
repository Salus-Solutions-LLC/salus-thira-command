// The gallery changes only matching captions. Exercise the delivered functions offline.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const read=f=>fs.readFileSync(require('node:path').join(__dirname,f),'utf8').replace(/\r/g,'').trim()
const prior=read('card-labels-r6.html'),html=read('service-gallery-r7b.html')
new vm.Script(html.slice(8,-9))
assert.ok(Buffer.byteLength(html)<15000)
const pages=s=>JSON.parse(s.split('const pages=')[1].split('\nconst seen')[0])
assert.deepEqual(pages(html),pages(prior))
const origin='https://www.salus.solutions'
const makeNode=data=>({data,isConnected:true})
const sound=makeNode('Salus_Solutions_Services Naration')
const fragment=makeNode('ommand')
const other=makeNode('Existing title')
const titleNodes=[sound,fragment,other].map(firstChild=>({firstChild,childNodes:[firstChild]}))
const items=new Map(Array.from({length:25},(_,i)=>['/services/'+i,'New '+i]))
function card(i,changes={}){
 const node=makeNode('Old '+i),img={alt:node.data,isConnected:true}
 const title={get textContent(){return node.data},node}
 const box={querySelectorAll:k=>k==='img'?[img]:[title],querySelector:()=>title}
 return {node,img,origin,parentElement:box,pathname:'/services/'+i,isConnected:true,querySelector:()=>img,...changes}
}
const normal=Array.from(items,(_,i)=>card(i))
const keep=[card(0,{origin:'https://example.invalid'}),card(1,{hash:'#other'}),card(2,{search:'?a'}),card(3)]
keep[3].img.alt='A meaningful photo description'
const ctx={location:{origin},document:{
 querySelectorAll:s=>s.includes('TrackName')?titleNodes:[...normal,...keep],
 createTreeWalker:t=>({nextNode:()=>t.node})
}}
const script=html.slice(html.indexOf('const caps='),html.indexOf('const labels='))
const sync=vm.runInNewContext(script+';photos',ctx,{timeout:1500})
sync(new Map([...items].slice(0,24)))
assert.equal(normal[0].img.alt,'Old 0')
sync(items);sync(items)
normal.forEach((a,i)=>{assert.equal(a.node.data,'New '+i);assert.equal(a.img.alt,a.node.data)})
keep.forEach((a,i)=>assert.equal(a.node.data,'Old '+i))
assert.equal(keep[3].img.alt,'A meaningful photo description')
assert.equal(sound.data,'Services')
assert.equal(fragment.data,'')
assert.equal(other.data,'Existing title')
normal[2].node.data='Separately edited'
normal[3].img.alt='Updated image description'
sync(new Map())
normal.forEach((a,i)=>{
 assert.equal(a.node.data,i===2?'Separately edited':'Old '+i)
 assert.equal(a.img.alt,i===3?'Updated image description':'Old '+i)
})
assert.equal(sound.data,'Salus_Solutions_Services Naration')
assert.equal(fragment.data,'ommand')
console.log('25 reversible captions, meaningful descriptions, untouched links, audio label, fragment and independent edits passed')
