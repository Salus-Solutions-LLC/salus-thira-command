// Load only on a dedicated public map page. No Member, personnel or device data.
// The host supplies the permission check and a referrer-restricted Maps JS browser key.
;(function (win) {
  'use strict'
  const doc = win.document
  const defaultOrigin = 'https://salcapa.salus.solutions'
  const denied = 'A public map requires an authorized HTTPS host and operator permission.'
  const unavailable = 'Google Maps is unavailable. Check authorization, billing and browser restrictions.'
  const pinStyles = {
    reported: ['R', '#35668b'], live: ['L', '#006e59'],
    stale: ['S', '#80500e'], exercise: ['E', '#70508d']
  }
  const itemKeys = ['id', 'lat', 'lng', 'title', 'status', 'source', 'accuracy', 'stamp']
  const titles = /^Public (reference point|city center|airport|river crossing|crossing|site|area|location|reference|station|port|road|bridge)( [1-9]\d{0,5})?$/
  const sources = new Set(['Natural Earth', 'County crossing inventory', 'Public reference',
    'Public airport inventory', 'FAA', 'USGS', 'NOAA', 'NWS', 'TxDOT', 'Exercise'])
  const accuracies = new Set(['Approximate city center', 'Public reference only',
    'Approximate location', 'Airport reference point', 'Approximate area', 'Exercise only'])
  let sdk, current, authFailed = false

  function exactFields(value, keys) {
    if (!value || typeof value !== 'object' || Reflect.ownKeys(value).length !== keys.length ||
        !keys.every(k => Object.getOwnPropertyDescriptor(value, k)?.hasOwnProperty('value'))) {
      throw new TypeError('Unexpected map data. Public reference fields only.')
    }
  }

  function position({lat, lng}) {
    if (!Number.isFinite(lat) || !Number.isFinite(lng) || Math.abs(lat) > 90 || Math.abs(lng) > 180) {
      throw new RangeError('Invalid public reference coordinates.')
    }
    return {lat, lng}
  }

  function validateItem(item) {
    exactFields(item, itemKeys)
    const {id, title, status, source, accuracy, stamp} = item
    if (typeof id !== 'string' || !/^(public|site)-[1-9]\d{0,5}$/.test(id) ||
        typeof title !== 'string' || !titles.test(title) ||
        typeof status !== 'string' || !Object.hasOwn(pinStyles, status) ||
        !sources.has(source) || !accuracies.has(accuracy) ||
        typeof stamp !== 'string' || !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{3})?Z$/.test(stamp) ||
        !Number.isFinite(Date.parse(stamp)) || new Date(stamp).toISOString() !== stamp.replace(/(\d\d:\d\d:\d\d)Z$/, '$1.000Z')) {
      throw new TypeError('Invalid public map reference. Use generic labels and UTC timestamps.')
    }
    const date = stamp.slice(0, 10).split('-').reverse().join('-')
    return {id, status, point: position(item), label: [title, status, source, accuracy, date + ' ' + stamp.slice(11, 16) + ' UTC'].join(' · ')}
  }

  function loadSdk(apiKey, nonce) {
    if (sdk) return sdk
    if (win.google?.maps || win.salusMapLoaded12 || win.gm_authFailure) {
      throw new Error('Use a dedicated public map page without another Google Maps instance.')
    }
    sdk = new Promise((resolve, reject) => {
      const script = doc.createElement('script')
      const timer = win.setTimeout(fail, 18000)
      function cleanup() {
        win.clearTimeout(timer)
        delete win.salusMapLoaded12
        script.onerror = null
        script.remove()
      }
      function fail() {
        cleanup()
        reject(new Error(unavailable))
      }
      win.gm_authFailure = () => {
        authFailed = true
        if (win.salusMapLoaded12) fail()
        current?.fail()
      }
      win.salusMapLoaded12 = () => {
        cleanup()
        if (!win.google?.maps?.importLibrary) reject(new Error(unavailable))
        else resolve(win.google.maps)
      }
      const url = new URL('https://maps.googleapis.com/maps/api/js')
      url.search = new URLSearchParams({key: apiKey, callback: 'salusMapLoaded12',
        loading: 'async', v: 'weekly', auth_referrer_policy: 'origin'}).toString()
      script.async = true
      script.referrerPolicy = 'origin'
      if (nonce) script.nonce = nonce
      script.onerror = fail
      script.src = url.href
      doc.head.append(script)
    })
    return sdk
  }

  async function mount(element, options = {}) {
    const {center, mapId, apiKey, nonce, authorize, onPick, authorizedOrigin = defaultOrigin} = options
    if (!(element instanceof win.HTMLElement) || element.ownerDocument !== doc ||
        !element.isConnected || element.childNodes.length || current) {
      throw new Error('A single empty, connected map panel is required.')
    }
    if (typeof mapId !== 'string' || !/^(?:[a-fA-F0-9]{16,64}|DEMO_MAP_ID)$/.test(mapId) ||
        typeof apiKey !== 'string' || !/^AIza[\w-]{35}$/.test(apiKey) ||
        (nonce != null && (typeof nonce !== 'string' || !/^[\w+\/-]{1,256}={0,2}$/.test(nonce))) ||
        (onPick != null && typeof onPick !== 'function')) {
      throw new TypeError('Provide a restricted browser key and a valid Google map ID.')
    }
    exactFields(center, ['lat', 'lng'])
    const origin = position(center)
    let map, traffic, panorama, markerLib, maps, mapLib, timer
    let selected = null, destroyed = false, generation = 0, markers = new Map()
    const session = {fail: () => {
      destroy()
      element.textContent = unavailable
    }}
    function allowed() {
      try {
        return !destroyed && !authFailed && element.isConnected &&
          win.location.protocol === 'https:' && win.location.origin === authorizedOrigin &&
          typeof authorize === 'function' && authorize() === true
      } catch { return false }
    }
    function guard() {
      if (!allowed()) {
        if (current === session) destroy()
        throw new Error(authFailed ? unavailable : denied)
      }
    }
    function removePins(list) {
      for (const {pin, pick} of list.values()) {
        pin.removeEventListener('gmp-click', pick)
        pin.map = null
      }
      list.clear()
    }
    function destroy() {
      if (destroyed) return
      destroyed = true
      generation++
      win.clearInterval(timer)
      win.removeEventListener('pagehide', destroy)
      removePins(markers)
      traffic?.setMap(null)
      panorama?.setVisible(false)
      if (map) maps.event?.clearInstanceListeners(map)
      if (current === session) {
        element.replaceChildren()
        current = undefined
      }
      map = traffic = panorama = null
    }
    function focus(id) {
      guard()
      const entry = markers.get(id)
      if (!entry) return false
      generation++
      panorama?.setVisible(false)
      if (selected) markers.get(selected).pin.zIndex = 0
      selected = id
      entry.pin.zIndex = 1
      map.panTo(entry.point)
      return true
    }
    function setItems(items) {
      guard()
      if (!Array.isArray(items) || items.length > 500) throw new RangeError('Use up to 500 public references.')
      const next = new Map()
      for (const item of items) {
        const data = validateItem(item)
        if (next.has(data.id)) throw new TypeError('Duplicate public map reference.')
        next.set(data.id, data)
      }
      for (const entry of next.values()) {
        const {id, point, label, status} = entry
        const [glyphText, background] = pinStyles[status]
        const pin = new markerLib.AdvancedMarkerElement({position: point, title: label,
          gmpClickable: true, zIndex: id === selected ? 1 : 0})
        pin.append(new markerLib.PinElement({background, borderColor: '#ffffff', glyphColor: '#ffffff', glyphText}))
        const pick = () => {
          if (!allowed()) return destroy()
          if (focus(id)) onPick?.(id)
        }
        pin.addEventListener('gmp-click', pick)
        entry.pin = pin
        entry.pick = pick
      }
      generation++
      panorama?.setVisible(false)
      removePins(markers)
      markers = next
      if (!markers.has(selected)) selected = null
      for (const {pin} of markers.values()) pin.map = map
      return markers.size
    }
    async function layer(mode) {
      guard()
      if (!['roads', 'satellite', 'terrain', 'traffic', 'street'].includes(mode)) {
        throw new TypeError('Unknown map view.')
      }
      const request = ++generation
      panorama?.setVisible(false)
      traffic?.setMap(null)
      if (mode !== 'street') {
        map.setMapTypeId(mode === 'roads' || mode === 'traffic' ? 'roadmap' : mode)
        if (mode === 'traffic') {
          traffic ||= new mapLib.TrafficLayer()
          traffic.setMap(map)
        }
        return true
      }
      const location = markers.get(selected)?.point || origin
      try {
        const {StreetViewService} = await maps.importLibrary('streetView')
        if (request !== generation) return false
        guard()
        const result = await new StreetViewService().getPanorama({location, radius: 100})
        if (request !== generation) return false
        guard()
        const pano = result?.data?.location?.pano
        if (!pano) return false
        panorama = map.getStreetView()
        panorama.setPano(pano)
        panorama.setVisible(true)
        return true
      } catch {
        if (!allowed()) destroy()
        return false
      }
    }

    guard()
    current = session
    win.addEventListener('pagehide', destroy)
    try {
      maps = await loadSdk(apiKey, nonce)
      guard()
      ;[mapLib, markerLib] = await Promise.all([maps.importLibrary('maps'), maps.importLibrary('marker')])
      guard()
      map = new mapLib.Map(element, {mapId, center: origin, zoom: 10, mapTypeId: 'roadmap',
        mapTypeControl: false, streetViewControl: false, clickableIcons: false, gestureHandling: 'cooperative'})
      guard()
      // Revoke an idle map if the hosting page withdraws the public-only grant.
      timer = win.setInterval(() => { if (!allowed()) destroy() }, 1000)
      return Object.freeze({setItems, destroy, focus, layer})
    } catch (error) {
      destroy()
      throw new Error(error?.message === denied ? denied : unavailable)
    }
  }
  win.SalusGoogleLayer = Object.freeze({mount})
})(window);
