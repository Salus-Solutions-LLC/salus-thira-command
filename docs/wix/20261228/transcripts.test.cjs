// Isolated markup contract tests. No network, credentials or media playback.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path')
const code=fs.readFileSync(path.join(__dirname,'transcripts.html'),'utf8').trim().slice(8,-9)
const tracks=JSON.parse(code.match(/const recordings=(.*)/)[1])
assert.equal(tracks.length,3)
assert.ok(!/fetch\(|\.innerHTML|localStorage|\.play\(/.test(code))
let dialog,button,focus,callback
function make(tag){
 return {tag,style:{},dataset:{},children:[],isConnected:true,
 append(...els){this.children.push(...els);if(els[0].tag==='dialog')dialog=els[0]},
 setAttribute(k,v){this[k]=v},close(){this.onclose()},focus(){focus=this},
 remove(){if(this===button)button=null;if(this===dialog)dialog=null;this.isConnected=false},
 showModal(){this.open=true}}
}
const player={after(el){button=el;el.previousElementSibling=this}}
let current,location={hostname:'www.salus.solutions',pathname:'/',search:''}
const root=make('root')
root.querySelector=q=>q==='.salusReadButton'?button:q==='.salusReading'?dialog:q==='#wix .audio audio[controls][src="https://music.wixstatic.com/mp3/'+current+'.mp3"]'?player:null
const document={querySelector:()=>({shadowRoot:root}),createElement:make}
const context={document,location,URLSearchParams,MutationObserver:class{observe(){} disconnect(){}},addEventListener(){},requestAnimationFrame(f){callback=f;return 1}}
vm.runInNewContext(code,context)
function text(el){return el.textContent+el.children.map(text).join('')}
for(const [p,id,title,body] of [...tracks,['/home',...tracks[0].slice(1)]]){
 location.pathname=p
 current=id
 callback()
 const old=button
 callback()
 assert.equal(old,button)
 assert.equal(button['aria-label'],'Read transcript for '+title)
 button.onclick()
 assert.ok(dialog.open)
 assert.equal(focus,dialog.children[1])
 assert.equal(text(focus),body.replaceAll('• ','').replaceAll('\n','')+(p==='/protection-advisor'?'[Recording ends here.]':''))
 dialog.children[0].children[1].onclick()
 assert.equal(focus,button)
 assert.ok(!dialog)
 button.onclick()
 current='changed'
 callback()
 assert.ok(!button&&!dialog)
 current=id
 location.search='?view=full'
 callback()
 assert.ok(!button)
 location.search=''
 location.pathname='/unrelated'
 callback()
 assert.ok(!button)
}
console.log('Three tracks and Home alias verified. Full text, focus, dismissal, repeat, source change, route isolation and full view passed.')
