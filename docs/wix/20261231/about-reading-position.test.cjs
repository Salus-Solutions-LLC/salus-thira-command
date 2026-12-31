'use strict'
// Isolated regression checks. No browser profile, network, cookies or inputs.
const fs = require('node:fs')
const vm = require('node:vm')
const path = require('node:path')
const assert = require('node:assert/strict')
const src = fs.readFileSync(path.join(__dirname,'about-links-r2.html'),'utf8').replace(/\r/g,'')
assert.equal(src.split('<script>').length, 2)
const script = new vm.Script(src.split('<script>')[1].split('</script>')[0])
let passed = 0
function sample(opts={}) {
  const location = {hostname:'www.salus.solutions',pathname:'/about',hash:'#customer-comments', ...opts}
  let now = 480, pos = 115, section = 700, timer, current, moves = 0, focuses = 0
  const body = {matches:()=>false}, events = {}
  const doc = {
    body, activeElement:body, visibilityState:'visible',
    querySelector:s => s.startsWith('main #comp-mtuj4j8g') ? current : null,
    getElementById:id => id === 'comp-mtj7rsln' ? {getBoundingClientRect:()=>({top:section})} : null
  }
  function heading() {
    return {matches:()=>false, offsetHeight:32, parentElement:{offsetHeight:8400}, isConnected:true,
      getBoundingClientRect:()=>({top:pos}),setAttribute:(k,v)=>{assert.equal(k,'tabindex');assert.equal(v,'-1')},
      focus:v=>{assert(v.preventScroll);doc.activeElement=current;focuses++}}
  }
  current = doc.activeElement = heading()
  script.runInNewContext({
    document:doc, location, performance:{now:()=>now}, innerHeight:800,
    addEventListener:(type,fn)=>{events[type]=fn},
    setInterval:fn=>{assert(!timer);timer=fn;return 11},
    clearInterval:id=>{assert.equal(id,11);timer=null},
    scrollBy:p=>{assert.equal(p.behavior,'instant');assert(Number.isFinite(p.top));pos-=p.top;section-=p.top;moves++}
  },{timeout:1000})
  return {
    event:(type,init={})=>events[type]?.({type,key:'PageDown',isTrusted:true,composedPath:()=>[],...init}),
    replace:missing=>{if(current)current.isConnected=false;current=missing?null:heading();pos=8125;doc.activeElement=body},
    scroll:y=>{pos=y;events.scroll?.()},
    advance:dt=>{now+=dt;timer?.()},
    check:()=>({pos,moves,focuses,section,watching:!!timer}),
    doc,location
  }
}
function test(check){check();passed++}
for(const trigger of ['touchstart','pointerdown','wheel','keydown']){
  test(()=>{
    const s=sample()
    s.event(trigger);s.scroll(-495);s.advance(80)
    assert.equal(s.check().moves,0)
    s.replace(true);s.advance(380)
    assert.equal(s.check().section,220)
    s.replace(false);s.advance(320)
    assert.equal(s.check().pos,-495)
    assert.equal(s.check().focuses,1)
    s.scroll(-385);s.advance(300)
    assert.equal(s.check().pos,-495)
    s.event(trigger);s.scroll(-980);s.advance(450)
    assert.equal(s.check().pos,-980);assert(!s.check().watching)
  })
}
for(const opts of [{hostname:'example.org'},{pathname:'/contact'},{hash:'#other'},{hash:''}]){
  test(()=>{
    const s=sample(opts)
    s.event('wheel');s.replace();s.advance(800)
    assert.equal(s.check().moves,0);assert(!s.check().watching)
  })
}
for(const cancel of ['hashchange','popstate','pagehide']){
  test(()=>{
    const s=sample()
    s.event('wheel');s.event(cancel);s.replace();s.advance(500)
    assert.equal(s.check().moves,0);assert(!s.check().watching)
  })
}
for(const evt of [{isTrusted:false},{key:'Tab'},{key:'Escape'},{composedPath:()=>[{matches:()=>true}]}]){
  test(()=>{
    const s=sample()
    s.event('keydown',evt);s.replace();s.advance(450)
    assert.equal(s.check().moves,0);assert(!s.check().watching)
  })
}
test(()=>{
  const s=sample()
  s.event('wheel');s.replace();s.doc.activeElement={matches:()=>true};s.advance(1000)
  assert(!s.check().watching);assert.equal(s.check().focuses,0);assert.equal(s.check().moves,0)
})
test(()=>{
  const s=sample()
  s.event('wheel');s.scroll(-350);s.advance(13500)
  s.event('keydown');s.replace();s.advance(500)
  assert(!s.check().watching);assert.equal(s.check().moves,0)
})
test(()=>{
  const s=sample()
  s.event('wheel');s.replace();s.doc.visibilityState='hidden';s.advance(300)
  assert(!s.check().watching);assert.equal(s.check().moves,0)
})
test(()=>{
  const s=sample()
  s.event('wheel');s.replace();s.advance(600);s.advance(2000)
  assert(!s.check().watching);assert.equal(s.check().moves,1)
})
test(()=>{
  const s=sample()
  s.event('wheel');s.scroll(655);s.advance(100);s.replace();s.advance(250)
  assert.equal(s.check().pos,655)
})
console.log(passed + ' position and navigation tests passed')
assert.equal(passed,20)
