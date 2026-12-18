# SalOPS™ public map viewer

The SalCAPA™ Common Operating Picture can open public city references without loading the Google SDK. The external map links work independently of this viewer. Search uses the bundled Natural Earth catalog of 7,342 approximate public centers. The KML download contains a public reference only. Record any operational judgments and the age of sources separately in the authorized workflow.

## Isolated deployment

1. Keep this folder outside the authenticated web root. Serve only this viewer directory on its own approved HTTPS origin. Keep this origin free of sensitive content, domain cookies and service workers with access to the dashboard. Set the viewer's Content-Security-Policy frame-ancestors directive to https://salcapa.salus.solutions. Disable device location, camera and microphone access. Allow only this exact viewer origin for dashboard framing.
2. After authorization, use a Salus-owned Google Cloud project with Maps JavaScript API enabled, billing in place, a JavaScript map ID and a dedicated browser key restricted by both API and HTTPS website referrer. Set quotas and alerts before activation. Never put secret keys or account credentials in either application.
3. Supply config.js at deployment. Set enabled to true, keep allowStandalone false, and set viewerOrigin to the exact viewer origin without a trailing slash. Provide the map ID and the restricted browser key for that viewer. Browser keys are visible to users. Keep the repository defaults disabled.
4. In a separate reviewed release, set copViewerOrigin in static/app.js to the identical authorized origin. Do not accept origin overrides from links, storage or user input. A permitted user must select a listed city and explicitly open the viewer. The viewer receives only the public coordinate pair and control messages. No person, case, address, route or device position is accepted.
5. Use the application release controls to roll back to the previous immutable image if needed. Disable the viewer deployment and remove its framing permission when retiring it.

## Verification

Run `node tests/cop-public-maps.cjs` with Playwright Chromium installed and `node tests/cop-google-provider.cjs` with Node.js. Verify the isolated viewer host, browser restrictions, Maps attribution, street coverage, quota errors, roles, session loss, sign-out and project changes in authorized staging before activation. Check traffic, terrain and satellite selection and confirm a failed SDK leaves the other public links usable. The current checks use an offline test environment. No live integration, automatic tracking, provider coverage or dispatch authority is established here.
