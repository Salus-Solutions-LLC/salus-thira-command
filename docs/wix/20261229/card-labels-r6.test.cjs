const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm')
process.chdir(__dirname)
const old=fs.readFileSync('page-introductions.html','utf8').replace(/\r/g,'').trim(),code=fs.readFileSync('card-labels-r6.html','utf8').replace(/\r/g,'').trim()
const digest=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
assert.equal(digest(old),'ed8fa76e76b0390ae3fd9b98ef3c85c7d78ac912e86132f251c6df61eafe6056')
assert.equal(digest(code),'a817e9ef30751fa3e1ad330a5207b9db6ca818b728ab38a00cb4a207e9057bc9')
const patch=code.slice(code.indexOf('// Match Wix card controls'),code.indexOf('function apply(){'))
assert.equal(code.replace(patch,'').replace(' nameCards(key)\n',''),old)
new vm.Script(code.slice(8,-9))
const names=Array.from({length:25},(_,i)=>({origin:'https://www.salus.solutions',pathname:'/services/service-'+i,textContent:'Service '+i}))
function link(i,label,patch={}){
 const a={...names[i],hash:'',search:'',isConnected:true,getAttribute(){return this.label},setAttribute(k,v){assert.equal(k,'aria-label');this.label=v},closest(){return true},label,...patch}
 return a
}
const good=names.flatMap((_,i)=>[link(i,'Button'),link(i,'Read More')])
const untouched=[link(2,'Existing'),link(1,'Button',{origin:'https://example.invalid'}),link(0,'Button',{search:'?more'}),link(6,'Button',{hash:'#section'}),link(4,'Button',{pathname:'/other'})]
let active=names.slice(0,24),visible=[...good,...untouched]
const ctx={location:{origin:names[0].origin},document:{querySelector:()=>({shadowRoot:{querySelectorAll:()=>active}}),querySelectorAll:()=>visible}}
const run=vm.runInNewContext(patch+';nameCards',ctx,{timeout:1000})
let start=visible.map(a=>a.label)
run('services');assert.deepEqual(visible.map(a=>a.label),start)
active=names;run('services');run('services')
for (let i=0;i<good.length;i++)assert.equal(good[i].label,(i%2?'Read More about ':'Explore ')+good[i].textContent)
assert.deepEqual(untouched.map(a=>a.label),start.slice(50))
good[1].label='Custom edit';good[2].pathname=names[4].pathname;run('services')
assert.equal(good[2].label,'Explore Service 4')
run('contact');start[1]='Custom edit'
assert.deepEqual(visible.map(a=>a.label),start)
console.log('Exact rollback, syntax, incomplete list, all 50 controls, 5 exclusions, reuse, exit and independent edits passed')
