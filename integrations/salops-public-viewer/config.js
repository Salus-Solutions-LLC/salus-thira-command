// Viewer deployment template only. Inject restricted browser configuration
// on the separate viewer host. Never put credentials in the parent bundle.
window.SalusMapDeployment = Object.freeze({
  enabled: false,
  allowStandalone: false,
  viewerOrigin: '',
  mapId: '',
  apiKey: ''
})
