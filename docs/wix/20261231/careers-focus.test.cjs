'use strict'
// The approved presentation and data-handling tests remain applicable. Check the two focus adjustments separately.
const assert = require('node:assert/strict')
const path = require('node:path')
const fs = require('node:fs')
const {Script} = require('node:vm')
require('./careers.test.cjs')
const read = rev => fs.readFileSync(path.join(__dirname,'careers-r'+rev+'.html'),'utf8').replace(/\r/g,'')
const old = read(1)
const changed = read(2)
const spacer = '#sc31 :is(a,button,select,input,summary){scroll-margin-block:108px}'
const point = '#sc31 :focus-visible{'
assert.equal(old.split(point).length,2)
assert.equal(changed.split(spacer).length,2)
const prior = " host.addEventListener('focusin',e=>{if(live?.host===host&&!live.swap)live.focus=e.target})"
const next = " host.addEventListener('focusin',e=>{\n  const a=e.target\n  if(live?.host===host&&!live.swap)live.focus=a\n  requestAnimationFrame(()=>{\n   if(a!==document.activeElement||!a.matches(':focus-visible'))return\n   const r=a.getBoundingClientRect()\n   if(all(document,'iframe[title=\"Wix Chat\"]').some(f=>{\n    const b=f.getBoundingClientRect()\n    return b.width>20&&b.width<160&&b.height>20&&b.height<160&&r.right+6>b.left&&r.left-6<b.right&&r.bottom+6>b.top&&r.top-6<b.bottom\n   }))a.scrollIntoView({block:'center',behavior:'instant'})\n  })\n })"
assert.equal(old.split(prior).length,2)
assert.equal(changed,old.replace(point,spacer+'\n'+point).replace(prior,next))
assert(!/\.click\(|\.submit\(|contentDocument|contentWindow|localStorage|\.focus\(|innerHTML|fetch\(|postMessage/.test(next))
assert(next.includes('a!==document.activeElement') && next.includes(':focus-visible'))
assert(next.includes('b.width<160') && next.includes('b.height<160'))
assert(changed.length < 15000)
assert(new Script(changed.slice(8,-10)))
console.log('Confirmed the focus margin and bounded keyboard visibility check')
