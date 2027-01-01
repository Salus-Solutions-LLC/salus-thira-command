const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const src=fs.readFileSync(__dirname+'/discovery-page.js','utf8').replace(/^import .*;$/gm,'')
const catalog=fs.readFileSync(__dirname+'/topic-index.html','utf8')
const rows=src.split('`')[1].split('\n').map(s=>s.split('|'))
const keys=rows.map(r=>r[0])
assert.equal(keys.length,new Set(keys).size)
assert(keys.every(k=>catalog.includes('"'+k+'"')))
;(async()=>{
for(const topic of [...keys,'?private','__proto__','constructor','',null]){
for(const org of ['salus','all','hftp','infragard','unknown',undefined]){
 let run
 const seen={},nodes={}
 const seo={links:[{rel:'canonical',href:'old'},{rel:'alternate',href:'alt'}],metaTags:[{name:'robots',content:'index'},{name:'description',content:'old'}],setTitle:t=>seen.title=t,setMetaTags:m=>seen.meta=m,setLinks:l=>seen.links=l}
 const $w=id=>(nodes[id]={})
 $w.onReady=fn=>{run=fn}
 vm.runInNewContext(src,{$w,seo,loc:{query:{topic,org}}})
 await run()
 if(!keys.includes(topic)||!['all','salus',undefined].includes(org)){assert.equal(Object.keys(seen).length,0);assert.equal(Object.keys(nodes).length,0);continue}
 const [,label,desc]=rows.find(row=>row[0]===topic)
 assert.equal(nodes['#text100'].text,label);assert.equal(nodes['#text101'].text,desc)
 assert(seen.title.includes(label));assert(desc.length>90&&desc.length<=160)
 assert.equal(seen.links.length,2)
 assert.equal(seen.links[1].href,'https://www.salus.solutions/discovery-library?topic='+topic)
 assert(seen.meta.some(m=>m.name==='robots'));assert.equal(seen.meta.filter(m=>m.name==='description').length,1)
 assert(seen.meta.some(m=>m.name==='description'&&m.content===desc))
}
}
console.log('Passed',keys.length,'topics, organization boundaries and invalid queries')
})().catch(e=>{console.error(e);process.exitCode=1})
