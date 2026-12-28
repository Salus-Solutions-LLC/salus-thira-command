const assert=require('node:assert/strict'),vm=require('node:vm')
const src=require('node:fs').readFileSync(require('node:path').join(__dirname,'video-guides.html'),'utf8').trim().slice(8,-9)
const guides=JSON.parse(src.match(/const guides=(.*)/)[1])
assert.deepEqual(guides.map(g=>g.length-3),[1,6])
assert.ok(!/fetch\(|\.innerHTML|localStorage|\.play\(/.test(src))
let frame,track,player
const location={hostname:'www.salus.solutions',pathname:'/',search:''}
function el(){return {children:[],style:{},dataset:{},append(...args){this.children.push(...args)},remove(){slot.children=[]},setAttribute(k,v){this[k]=v},hasAttribute(k){return k in this}}}
const slot=el()
slot.append=n=>{n.parentElement=slot;slot.children.push(n)}
slot.querySelector=()=>slot.children[0]
const root={querySelector:q=>q==='#ssRoute .ssProof'?slot:slot.children[0]}
const document={body:{},createElement:el,querySelector:q=>q==='#salus-public-site'?{shadowRoot:root}:q==='video[controls][src="'+track+'"]'?player:null}
vm.runInNewContext(src,{document,location,URLSearchParams,requestAnimationFrame(f){frame=f;return 1},MutationObserver:class{observe(){}},addEventListener(){}})
for(const [path,url,title,...content] of guides){
 location.pathname=path
 track=url
 player=el()
 frame();frame()
 assert.equal(slot.children.length,1)
 assert.equal(player['aria-label'],title)
 const block=slot.children[0]
 assert.equal(block.children[0].textContent,'Video guide · '+title)
 assert.deepEqual(block.children.slice(1).map(p=>[p.children[0].textContent,p.children[1].trim()]),content)
 track='replacement';frame()
 assert.equal(slot.children.length,0)
 track=url;location.search='?view=full';frame();assert.equal(slot.children.length,0)
 location.search='';player['aria-label']='existing';frame()
 assert.equal(player['aria-label'],'existing')
 location.pathname='/other';frame();assert.equal(slot.children.length,0)
}
console.log('Both original video guides, times, existing labels, duplicates, source replacement and route isolation passed.')
