const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict')
const s=fs.readFileSync(__dirname+'/team-directory.html','utf8').trim().slice(8,-9)
new vm.Script(s)
class El {
 constructor(tag){this.tag=tag;this.children=[];this.value='';this.textContent=''}
 append(n){this.children.push(n)}
 setAttribute(k,v){this[k]=v}
 attachShadow(){return this}
 all(t){return (this.tag===t?[this]:[]).concat(this.children.flatMap(e=>e.all(t)))}
}
const ctx={location:{hostname:'www.salus.solutions'},document:{createElement:t=>new El(t)}}
vm.runInNewContext(s.split('let active,root')[0]+'this.build=build;this.roster=roster;this.order=order})()',ctx)
const {roster,order,build}=ctx
assert.equal(new Set(order).size,19);assert.equal(new Set(roster.map(r=>r[0])).size,19)
const page=build(roster.map(([slug])=>({image:'sample',name:slug,title:'Title',href:'/team/'+slug,keywords:'Practice'})),['Full introduction'])
const input=page.all('input')[0],filter=page.all('select')[0],visible=()=>page.all('a').filter(a=>a.className==='card'&&!a.hidden)
assert.equal(visible().length,19)
assert.equal(page.all('img').length,19)
for(let i=0;i<6;i++){filter.value=String(i);filter.onchange();assert.equal(visible().length,roster.filter(r=>r[1]===i).length)}
page.all('button')[0].onclick=page.all('button')[0].onclick.bind(page)
input.focus=()=>{}
page.all('button')[0].onclick()
for(const [slug] of roster){input.value=slug;input.oninput();assert.equal(visible().length,1);assert.equal(visible()[0].href,'/team/'+slug)}
input.value='nobody-here';input.oninput();assert.equal(visible().length,0)
page.all('button')[0].onclick();assert.equal(visible().length,19)
console.log('Passed directory, 19 destinations, six areas, empty state and reset')
