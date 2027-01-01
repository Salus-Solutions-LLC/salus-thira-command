// Run with node --test film-resume.test.cjs in this directory. No network or credentials.
'use strict'
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm')
const test=require('node:test')
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8').trim().replace(/\r/g,'')
const before=read('film-players-03b.html'),after=read('film-players-04.html')
const data=JSON.parse(read('film-search-01.json'))
const from=after.indexOf("const status=q('[role=status]')")
const to=after.indexOf('video.width =',from)
assert(from>0&&to>from)
const block=after.slice(from,to)
test('the recovery change keeps captions, script placement, search and controls intact',()=>{
  assert(Buffer.byteLength(after)<15000)
  new vm.Script(after.slice('<script>'.length,after.indexOf('</script>')))
  const clean=s=>s.split('\n').map(l=>l.trim()).filter(l=>!l.startsWith('//')).join('\n')
  assert.equal(clean(before.slice(0,before.indexOf("video.addEventListener('error',"))),clean(after.slice(0,from)))
  assert.equal(clean(before.slice(before.indexOf('video.width =')).replaceAll("q('[role=status]').textContent","status.textContent")),clean(after.slice(to)))
  assert.equal(Object.keys(data).length,4)
})
function setup(route){
  const events={}, actions=[]
  const video={
    currentTime:0, error:null,
    addEventListener(tag,run){events[tag]=run},
    focus(options){assert.equal(options.preventScroll,true);actions.push('focus')},
    load(){actions.push('load');this.currentTime=0;this.error=null},
    play(){actions.push('play');return this.block?Promise.reject(new Error('gesture')):Promise.resolve()}
  }
  const status={
    items:[],
    set textContent(text){this.items=[text]},
    replaceChildren(...items){this.items=items}
  }
  new vm.Script(block).runInNewContext({item:{path:route},video,q:sel=>{
    assert.equal(sel,'[role=status]')
    return status
  }, create:(tag,text)=>({tag,text})},{timeout:1000})
  return {events,video,status,actions}
}
for(const [route,entry] of Object.entries(data)){
  test(route+' preserves position and points to the corresponding official video only on error',()=>{
    const {events,video,status,actions}=setup(route)
    assert.deepEqual(status.items,[])
    video.currentTime=18.57
    video.error={code:2}
    events.error()
    assert.deepEqual(actions,[])
    const [message,button,link]=status.items
    assert.match(message,/transcript/)
    assert.equal(button.type,'button')
    assert.equal(link.href,entry.sameAs)
    assert.equal(link.target,'_blank')
    assert.equal(link.rel,'noreferrer')
    button.onclick()
    assert.deepEqual(actions,['focus','load','play'])
    assert.equal(video.currentTime,18.57)
    video.currentTime=0
    video.error={code:2}
    events.error()
    assert.equal(status.items.length,3)
    assert.equal(actions.length,3)
    status.items[1].onclick()
    assert.equal(video.currentTime,18.57)
    events.playing()
    assert.deepEqual(status.items,[''])
    video.currentTime=0
    events.error()
    status.items[1].onclick()
    assert.equal(video.currentTime,0)
  })
}
test('an unlisted page gets no channel link, or automatic navigation',()=>{
  const {events,status,actions}=setup('/no-association')
  events.error()
  assert.equal(status.items.length,2)
  assert.deepEqual(actions,[])
})
test('a browser requiring a user gesture explains the next step',async()=>{
  const {events,video,status}=setup('/contact')
  video.block=true
  events.error()
  status.items[1].onclick()
  await new Promise(done=>setImmediate(done))
  assert.deepEqual(status.items,['Select Play to continue.'])
})
