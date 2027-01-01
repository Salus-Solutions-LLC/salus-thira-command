// Run with node --test film-seek.test.cjs in this directory. No network or credentials.
'use strict'
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm')
const test=require('node:test')
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8').trim().replace(/\r/g,'')
const before=read('film-players-04.html'),after=read('film-players-05.html')
const data=JSON.parse(read('film-search-01.json'))
const from=after.indexOf("const status=q('[role=status]')")
const to=after.indexOf('video.width=',from)
assert(from>0&&to>from)
const block=after.slice(from,to)
test('the recovery change keeps captions, script placement, search and controls intact',()=>{
  assert(Buffer.byteLength(after)<15000)
  new vm.Script(after.slice('<script>'.length,after.indexOf('</script>')))
  const compact=s=>s.replace(/ (===|!==|=>|&&|\|\||=) /g,'$1')
  const mark=before.indexOf("const status=q('[role=status]')")
  assert(mark>0)
  assert.equal(compact(before.slice(0,mark)),after.slice(0,from))
  assert.equal(compact(before.slice(before.indexOf('video.width ='))),after.slice(to))
  assert.equal(Object.keys(data).length,4)
})
function setup(route,connected=true,online=true){
  const events={}, actions=[]
  const video={
    currentTime:0, error:null,
    addEventListener(tag,run){events[tag]=run},
    focus(options){assert.equal(options.preventScroll,true);actions.push('focus')},
    load(){actions.push('load');this.currentTime=0;this.error=null},
    play(){actions.push('play');return this.block?Promise.reject(new Error('gesture')):Promise.resolve()}
  }
  const status={
    items:[],get textContent(){return this.items[0]},
    set textContent(text){this.items=[text]},
    replaceChildren(...items){this.items=items}
  }
  new vm.Script(block).runInNewContext({host:{isConnected:connected},navigator:{onLine:online},item:{path:route},video,q:sel=>{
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

function seekError(x,t=60.25,paused=true,code=2,seeking=true){
  Object.assign(x.video,{currentTime:t,seeking,paused,error:{code}})
  x.events.error()
}
for (const paused of [true,false]){
  test('one network recovery preserves time when '+(paused?'paused':'playing'),()=>{
    const x=setup('/about')
    seekError(x,131.82,paused)
    assert.deepEqual(x.actions,paused?['load']:['load','play'])
    assert.equal(x.video.currentTime,131.82)
    assert.equal(x.video.preload,'metadata')
    assert.deepEqual(x.status.items,['Loading video…'])
    x.events.seeked()
    assert.deepEqual(x.status.items,[''])
    seekError(x,55.55,paused)
    assert.deepEqual(x.actions,paused?['load']:['load','play'])
    assert.equal(x.status.items[1].text,'Retry video')
    assert.equal(x.status.items[2].href,data['/about'].sameAs)
    x.status.items[1].onclick()
    assert.equal(x.video.currentTime,55.55)
  })
}
test('a repeated failure before metadata cannot loop or lose the last time',()=>{
  const x=setup('/contact')
  seekError(x)
  seekError(x,0)
  assert.deepEqual(x.actions,['load'])
  assert.equal(x.status.items[1].text,'Retry video')
  x.events.seeked()
  assert.equal(x.status.items[1].text,'Retry video')
  x.status.items[1].onclick()
  assert.equal(x.video.currentTime,60.25)
})
for (const [label,attached,online,time,code,seeking]of [
  ['offline',true,false,18,2,true],['detached',false,true,18,2,true],
  ['at the beginning',true,true,0,2,true],['cancelled',true,true,30,1,true],
  ['decoder',true,true,33,3,true],['unsupported format',true,true,33,4,true],
  ['outside a seek',true,true,33,2,false]
])test(label+' keeps the manual choices without a repeat load',()=>{
  const x=setup('/about',attached,online)
  seekError(x,time,true,code,seeking)
  assert.deepEqual(x.actions,[])
  assert.equal(x.status.items[1].text,'Retry video')
  assert.equal(x.status.items[2].href,data['/about'].sameAs)
})
test('failed playback permission does not start a loop or dismiss the instruction',async()=>{
  const x=setup('/about')
  x.video.block=true
  seekError(x,42,false)
  await new Promise(resolve=>setImmediate(resolve))
  x.events.seeked()
  assert.deepEqual(x.actions,['load','play'])
  assert.deepEqual(x.status.items,['Select Play to continue.'])
})
