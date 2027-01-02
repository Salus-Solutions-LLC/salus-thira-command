const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict')
const html=fs.readFileSync(__dirname+'/practitioner-experience.html','utf8').trim()
const js=html.slice(8,-9)
new vm.Script(js)
const ctx={location:{hostname:'www.salus.solutions'}}
vm.runInNewContext(js.split('let active,frame')[0]+'this.layout=layout;this.stamp=stamp;this.entries=entries})()',ctx)
assert.equal(Object.values(ctx.entries).length,19)
const clean=ss=>ss.join('').replace(/[\s\uE201]/g,'')
let n=0
function check(row,src){
 const result=ctx.layout(row,src)
 assert.ok(result)
 assert.equal(clean(result.flatMap(x=>x[1])),clean(src))
 assert.ok(!ctx.layout(row,src.slice(1)))
 assert.ok(!ctx.layout(row,[...src,'New qualification']))
 assert.ok(!ctx.layout(row,[...src.slice(0,-1),'Revised role']))
 n++
}
for(const row of Object.values(ctx.entries)){
 const src=Array.from({length:row.at(-1)},(_,i)=>'Experience '+i+'. Qualification. Skill.')
 check([ctx.stamp(src),...row.slice(1)],src)
}
if(process.argv[2]){
 const saved=JSON.parse(fs.readFileSync(process.argv[2],'utf8'))
 for(const [path,records] of Object.entries(saved))check(ctx.entries[path.slice(6)],records.slice(0,-10))
}
console.log(n+' exact source-preservation and change detection cases passed')
