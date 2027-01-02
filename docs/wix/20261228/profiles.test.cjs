const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const html=fs.readFileSync(__dirname+'/profiles.html','utf8').trim()
assert.ok(html.startsWith('<script>')&&html.endsWith('</script>'))
assert.doesNotMatch(html,/innerHTML|fetch\(|localStorage|cookie|https?:\/\//)
const script=new vm.Script(html.slice(8,-9))
function check(path,type,missing=false,host='www.salus.solutions'){
 const el=()=>({textContent:'Example',dataset:{},remove(){this.removed=true},removeAttribute(){},cloneNode(){return el()}})
 const nodes={},extras=[],styles=[]
 const sec={...el(),querySelector(q){return missing&&q.endsWith('leyl0aeg')?null:nodes[q]??=el()},querySelectorAll(){return []},contains:n=>!n.removed,append(...a){extras.push(...a)}}
 const duo={firstElementChild:el(),querySelector:el}
 const route={dataset:{detail:path.slice(1)},querySelector:()=>duo}
 const shadowRoot={querySelector:()=>route,append(e){styles.push(e)}}
 const article={...el(),children:[el(),el(),el()].map(e=>({...e,querySelector:()=>null})),textContent:'x'.repeat(250),querySelector:el,closest:()=>null}
 const document={createElement:el,getElementById:()=>null,head:{append(){}},body:{},querySelector:q=>q==='#ss31'?{shadowRoot}:sec,querySelectorAll:()=>[article]}
 let render
 const location={hostname:host,pathname:path}
 script.runInNewContext({location,document,addEventListener(){},MutationObserver:class{observe(){}disconnect(){}},requestAnimationFrame(f){render=f;return 1}})
 render?.();render?.()
 assert.equal(sec.dataset.salusRead,type)
 assert.equal(article.dataset.sbArticle,['/team','/services','/about','/salthira'].includes(path)?'':undefined)
 assert.equal(extras.length,type==='profile'?2:0)
 assert.equal(styles.length,type==='profile'?1:0)
 if(type){
  assert.equal(Object.values(nodes).filter(n=>n.dataset.sb==='story').length,1)
  assert.equal(Object.values(nodes).filter(n=>n.dataset.sb==='photo').length,1)
  location.pathname='/contact';render()
  assert.ok(extras.concat(styles).every(n=>n.removed))
 }
}
check('/team/example','profile')
check("/team/-test-'person'","profile")
check('/services/example','service')
check('/team/example',undefined,true)
check('/team/example',undefined,false,'other.example')
for(const p of ['/team','/','/contact','/services','/team/one/other','/checkout','/account'])check(p)
check('/about')
check('/salthira')
console.log('14 route, scope, repeat render, incomplete template and cleanup checks passed')
