const fs = require('node:fs'), vm = require('node:vm'), zlib = require('node:zlib')
const assert = require('node:assert/strict'), crypto = require('node:crypto')
const expected = {
  "SalCAPA": "808d088692f54782e8cd8d6092e7bc89689a6c28b5df8cffc9225eb828c8088a",
  "SalINTEL": "28ef921177322ea93c830ffbe57960123b93921cfaa106269d23f074a61a73e3",
  "SalTHIRA": "5e0e140cb7a36c889c97371a3b8185daa976366727bae5c151fa6a8a995d043a",
  "SalOPS": "64fe2889288611de9ce8f8f99f85b13c542db2ef3baf05ea150053b17f5369e1"
}
function read(name) {
 const html = fs.readFileSync(__dirname + '/process-' + name + '.html','utf8').replace(/\r\n/g,'\n')
 assert(Buffer.byteLength(html) < 15000)
 const js = html.slice(8,-9)
 new vm.Script(js)
 assert(!/fetch\(|XMLHttpRequest|localStorage|document\.cookie|eval\(/.test(js))
 return js
}
const data = read('assets')
const display = read('display')
const encoded = data.match(/window\.salusArt28="([A-Za-z0-9+/=]+)"/)[1]
const vectors = JSON.parse(zlib.gunzipSync(Buffer.from(encoded,'base64')))
assert.equal(vectors.length,4)
Object.keys(expected).forEach((name,i) => {
 const svg = vectors[i]
 assert.equal(crypto.createHash('sha256').update(svg).digest('hex'),expected[name])
 assert(svg.includes('<svg ') && svg.includes(name+'™'))
 assert(!/<script|<foreignObject|href=| on[a-z]+=/i.test(svg))
 assert(display.includes(name))
})
assert(display.includes("if(i<0||!blob)return"))
assert(display.includes('showModal()'))
assert.equal(crypto.createHash('sha256').update('<script>'+display+'</script>').digest('hex'), '045f08bd5b957a6c272e5956b76936040e898668ec3fb284379d94a900f1b665')
for (const key of ['0 0 3651 2052','0 0 778 653','/how-salus-works','data-salus-overview','data-salus-flow','hit.before(block)',
 '#comp-mtt19unh','#comp-mtssng8h','svg:not([viewBox])']) {
 assert(display.includes(key))
}
console.log('Four approved graphics, overview selector and inline display source passed')
