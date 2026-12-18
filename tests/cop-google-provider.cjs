// Isolated exercise only. There is no network, DOM or Google provider in this test.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const code = fs.readFileSync(require.resolve('../integrations/salops-public-viewer/gmap12.js'), 'utf8')
const origin = 'https://salcapa.salus.solutions'
const center = {lat: 29.42, lng: -98.49}
const item = {id: 'public-1', ...center, title: 'Public reference point',
  status: 'reported', source: 'Natural Earth', accuracy: 'Approximate city center',
  stamp: '2026-12-17T10:30:00.000Z'}
const crossing = {...item, id: 'site-2', lat: 29.41, title: 'Public crossing 3',
  status: 'stale', accuracy: 'Public reference only', source: 'County crossing inventory'}

async function test() {
  const pins = [], panorama = {
    setVisible(v) { this.visible = v }, setPano(id) { this.id = id }
  }
  let map, traffic, script, picked, streetRequest, heartbeat, grant = true, scriptCount = 0
  class Panel {
    childNodes = []
    isConnected = true
    replaceChildren() { this.childNodes = [] }
  }
  const modules = {
    maps: {
      Map: class {
        constructor(el, options) { map = this; this.options = options; el.childNodes.push('map') }
        panTo(p) { this.point = p }
        setMapTypeId(id) { this.mode = id }
        getStreetView() { return panorama }
      },
      TrafficLayer: class { setMap(m) { traffic = m } }
    },
    marker: {
      AdvancedMarkerElement: class extends EventTarget {
        constructor(options) { super(); pins.push(this); this.options = options }
        append(p) { this.child = p }
      },
      PinElement: class { constructor(opts) { this.opts = opts } }
    },
    streetView: { StreetViewService: class {
      async getPanorama(opts) {
        streetRequest = opts
        return {data: {location: {pano: 'sample-pano'}}}
      }
    }}
  }
  const document = {
    createElement(tag) { assert.equal(tag, 'script'); return {remove() {}} },
    head: {append(s) {
      scriptCount++
      script = s
      window.google = {maps: {importLibrary: async name => modules[name]}}
      window.salusMapLoaded12()
    }}
  }
  const window = {
    location: {protocol: 'https:', origin}, HTMLElement: Panel, document,
    setTimeout, clearTimeout, setInterval(fn) { heartbeat = fn }, clearInterval() {},
    addEventListener() {}, removeEventListener() {}
  }
  vm.runInNewContext(code, {window, URL, URLSearchParams})
  const {mount} = window.SalusGoogleLayer
  const panel = new Panel()
  panel.ownerDocument = document
  const opts = {center, mapId: 'DEMO_MAP_ID', apiKey: 'AI' + 'za' + 'x'.repeat(35),
    nonce: 'fixture', authorize: () => grant, onPick: id => { picked = id }}
  for (const bad of [{authorize: () => false}, {authorize: () => 1}, {center: {...center, person: 'x'}},
    {mapId: ''}, {apiKey: ''}, {center: {lat: NaN, lng: 0}}, {authorizedOrigin: 'https://not.invalid'}]) {
    await assert.rejects(mount(panel, {...opts, ...bad}))
  }
  window.location.protocol = 'http:'
  await assert.rejects(mount(panel, opts))
  assert.equal(scriptCount, 0)
  window.location.protocol = 'https:'
  const api = await mount(panel, opts)
  assert.equal(scriptCount, 1)
  assert.equal(map.options.center.lat, center.lat)
  assert.equal(map.options.center.lng, center.lng)
  assert.equal(new URL(script.src).origin, 'https://maps.googleapis.com')
  assert.equal(script.nonce, opts.nonce)
  assert.equal(script.referrerPolicy, 'origin')
  assert.equal(api.setItems([item, crossing]), 2)
  assert.equal(pins[0].options.position.lat, item.lat)
  assert.equal(pins[0].options.position.lng, item.lng)
  assert.equal(pins[1].options.position.lat, crossing.lat)
  assert.equal(pins[1].options.position.lng, crossing.lng)
  for (const bad of [{person: 'x'}, {title: '<img>'}, {source: 'private'}, {id: 'phone-2'},
    {lat: 91}, {lng: Infinity}, {status: 'bad'}, {accuracy: 'password'}, {stamp: '2026-02-31T10:00:00Z'}]) {
    assert.throws(() => api.setItems([item, {...crossing, ...bad}]))
  }
  assert.throws(() => api.setItems([item, item]))
  assert.equal(pins.length, 2)
  assert.equal(api.focus('missing'), false)
  pins[1].dispatchEvent(new Event('gmp-click'))
  assert.equal(picked, crossing.id)
  assert.equal(map.point.lat, crossing.lat)
  assert.equal(await api.layer('street'), true)
  assert.equal(streetRequest.location.lat, crossing.lat)
  assert.equal(panorama.visible, true)
  assert.equal(panorama.id, 'sample-pano')
  assert.equal(await api.layer('traffic'), true)
  assert.equal(traffic, map)
  assert.equal(panorama.visible, false)
  for (const [view, id] of [['satellite', 'satellite'], ['terrain','terrain'], ['roads','roadmap']]) {
    await api.layer(view)
    assert.equal(map.mode, id)
    assert.equal(traffic, null)
  }
  await assert.rejects(api.layer('unknown'))
  const pending = api.layer('street')
  api.focus(item.id)
  assert.equal(await pending, false)
  api.setItems([])
  assert.equal(pins[1].map, null)
  await api.layer('street')
  assert.equal(streetRequest.location.lat, center.lat)
  grant = false
  heartbeat()
  assert.equal(panel.childNodes.length, 0)
  assert.throws(() => api.setItems([item]))
  api.destroy()
  grant = true
  const again = await mount(panel, opts)
  assert.equal(scriptCount, 1)
  window.gm_authFailure()
  await assert.rejects(again.layer('roads'))
  assert.equal(panel.childNodes.length, 0)
  console.log('Public Google map adapter passed isolated provider checks')
}
test().catch(error => {console.error(error); process.exitCode = 1})
