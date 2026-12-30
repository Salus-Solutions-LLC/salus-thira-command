const assert=require('node:assert/strict'),{chromium,devices}=require('playwright'),fs=require('node:fs')
const expected=JSON.parse(fs.readFileSync(__dirname+'/groups-search.json','utf8'))
const src=process.argv[2],out=process.env.SALUS_CHECK_OUT
assert(['before','live'].includes(src)&&out&&!fs.existsSync(out))
assert.equal(expected.tags.filter(t=>t.props?.name?.startsWith('twitter:')).length,2)
assert.equal(expected.tags.filter(t=>t.props?.property?.startsWith('og:')).length,2)
assert.equal(expected.url,'https://www.salus.solutions/groups')
assert(expected.title.length<=60&&expected.description.length<=160&&expected.tags.length===6)
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
try{for(const [profile,w] of [['desktop',1366],['iPhone 13',390],['Pixel 7',412]]){
const p=await b.newPage({...(devices[profile]||{}),viewport:{width:w,height:880},screen:{width:w,height:880},deviceScaleFactor:1,serviceWorkers:'block'})
const j={w}
try{const r=await p.goto(expected.url,{waitUntil:'domcontentloaded',timeout:35000});assert.equal(r.status(),200);await p.waitForTimeout(4050)
const parts=await p.evaluate(html=>{
const meta=d=>{const tags=k=>[...d.querySelectorAll('meta[name="'+k+'"],meta[property="'+k+'"]')].map(e=>e.content)
return {title:d.title,description:tags('description'),social:tags('og:title').concat(tags('twitter:title')),socialDescription:tags('og:description').concat(tags('twitter:description')),canonical:d.querySelector('link[rel=canonical]')?.href,robots:tags('robots'),ogImage:tags('og:image').filter(x=>x.startsWith('https://static.wixstatic.com/')).length}}
return {raw:meta(new DOMParser().parseFromString(html,'text/html')),rendered:meta(document)}
},await r.text())
for(const part of [parts.raw,parts.rendered]){
 assert.equal(part.canonical,expected.url)
 assert.equal(part.ogImage,1)
 assert(!part.robots.some(x=>x.includes('noindex')))
 if(src==='live'){assert.equal(part.title,expected.title);assert.deepEqual(part.description,[expected.description]);assert.deepEqual(part.social,[expected.title,expected.title]);assert.deepEqual(part.socialDescription,[expected.description,expected.description])}
 else{assert.equal(part.title,'Groups | Salus Solutions');assert.equal(part.description.length,0)}
}
j.ok=true
}catch(e){j.err=e.name;process.exitCode=1}finally{j.at=new Date().toISOString();fs.appendFileSync(out,JSON.stringify(j)+'\n');console.log(w,j.ok||j.err);await p.close()}
}}finally{await b.close()}})().catch(e=>{console.log(e.name);process.exitCode=1})