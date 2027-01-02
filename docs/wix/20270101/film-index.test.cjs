'use strict'
// Run offline with node --test film-index.test.cjs in this folder.
const {test}=require('node:test')
const assert=require('node:assert/strict')
const path=require('node:path')
const fs=require('node:fs')
const read=file=>fs.readFileSync(path.join(__dirname,file),'utf8').replace(/\r/g,'').trim()
const entries=JSON.parse(read('film-search-01.json'))
const source=read('film-catalog-01.html')
const films=JSON.parse(source.split('window.salusPublicFilms01 = ')[1].split('\n  window.dispatchEvent')[0])
const before=read('film-players-02.html')
const after=read('film-players-03b.html')
const mapping=[
  ['/about','onWZPwur-1w',136,42],
  ['/services/executive-protection','JhDIhz4O3Ao',112,34],
  ['/services/investigations','0gVzo9uie9g',52,20],
  ['/contact','0h_W3gcvS9Y',125,37]
]
test('each visible film has its own listing, poster and public video',()=>{
  assert.equal(films.length,4)
  assert.deepEqual(Object.keys(entries).sort(),mapping.map(a=>a[0]).sort())
  for(const k of ['thumbnailUrl','contentUrl','sameAs','name','description']){
    assert.equal(new Set(Object.values(entries).map(f=>f[k])).size,4)
  }
})
for(const [route,id,duration,count] of mapping)test('listing matches visible film at '+route,()=>{
  const f=films.find(v=>v.path===route),d=entries[route],json=JSON.stringify(d)
  assert(f&&d)
  assert(!/[<>]/.test(json)&&Buffer.byteLength(json)<4096)
  assert.equal(d['@context'],'https://schema.org')
  assert.equal(d['@type'],'VideoObject')
  assert.equal(d.inLanguage,'en')
  assert.deepEqual(d.publisher,{'@type':'Organization',name:'Salus Solutions LLC'})
  assert.equal(d.name,f.title)
  assert.equal(d.description,f.copy)
  assert.equal(d.contentUrl,f.video)
  assert.equal(d.thumbnailUrl,f.poster)
  assert.equal(d.sameAs,'https://www.youtube.com/watch?v='+id)
  assert.equal(d.duration,'PT'+duration+'S')
  if(route==='/about') assert.equal(d.uploadDate,'2027-01-02T02:09:06Z')
  else assert.match(d.uploadDate,/^2027-01-01T\d\d:\d\d:\d\dZ$/)
  assert(Number.isFinite(Date.parse(d.uploadDate)))
  assert.match(d.contentUrl,/^https:\/\/video\.wixstatic\.com\/video\/9d89df_[a-f0-9]{32}\/720p\/mp4\/file\.mp4$/)
  assert.match(d.thumbnailUrl,/^https:\/\/static\.wixstatic\.com\/media\/9d89df_[a-f0-9]{32}~mv2\.jpg$/)
  assert.equal(f.cues.length,count)
  for(const [i,[start,end,label]] of f.cues.entries()){
    assert(label.trim()&&start>=0&&start<end&&end<=duration*1000)
    if(i>0)assert(f.cues[i-1][1]<=start)
  }
  const isService=route.startsWith('/services/')
  assert.equal(after.includes(id),isService)
  if(isService)assert(after.includes(JSON.stringify([
    d.contentUrl.split('/')[4].slice(7),d.uploadDate.slice(11,19),duration,id,route
  ])))
})
test('media controls, layout, contact and caption behavior remain intact',()=>{
  for(const text of [source,after])assert(Buffer.byteLength(text)<15000)
  assert.equal(after.replace(/function describe\(item\)\{[\s\S]*?\n\}\nlet mounted/,'let mounted')
    .replace('  const data = describe(item)\n','')
    .replace('clean(){data?.remove();stop();restore()}','clean(){stop();restore()}'),before)
})
