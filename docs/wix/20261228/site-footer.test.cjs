// Run with node site-footer.test.cjs. Public presentation data only.
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const {gunzipSync} = require('node:zlib')
const {createHash} = require('node:crypto')
const source = fs.readFileSync(path.join(__dirname, 'site-footer.html'), 'utf8').replace(/\r\n/g, '\n').trim()
assert.equal(createHash('sha256').update(source).digest('hex'), '2fcbb4328bf2180ea2a7c4fc5752d362c01b82621ea28b8cefffc2c72b101591')
assert.match(source, /^<script>[\s\S]*<\/script>$/)
assert.ok(Buffer.byteLength(source) <= 15000)
const payload = source.match(/atob\('([A-Za-z0-9+/=]+)'\)/)[1]
const [markup, icons, layout] = JSON.parse(gunzipSync(Buffer.from(payload, 'base64')).toString('utf8'))
assert.doesNotMatch([markup, ...icons, layout].join(''), /<script|onload=|onerror=|<iframe|<foreignObject/i)
assert.doesNotMatch(source, /fetch\(|localStorage|document\.cookie|XMLHttpRequest|\.submit\(|eval\(/)
assert.equal(icons.length, 3)
for (const icon of icons) assert.match(icon, /<svg\b/)
assert.equal((markup.match(/width="86" height="44"/g) || []).length, 3)
assert.equal((markup.match(/<details\b/g) || []).length, 4)
assert.equal((markup.match(/<a /g) || []).length, 26)
for (const text of ['LinkedIn', 'YouTube', 'Compliance Podcast Network', 'Protected Member Login',
  'https://www.linkedin.com/company/salus-solutions-emergency-management/',
  'https://www.youtube.com/@salussolutions4638', 'https://compliancepodcastnetwork.net/?s=salus+solutions',
  'https://www.salus.solutions/contact', 'https://salcapa.salus.solutions/',
  'Non-disclosure and anonymity are critical components to our operations, thus photographs and images may be real or generated.'
]) assert.ok(markup.includes(text), text)
assert.ok(layout.includes('data-inquiry'))
for (const selector of ['#comp-lf15xkxo form', 'footer#SITE_FOOTER', 'footer.foot']) assert.ok(source.includes(selector))
console.log('Verified published footer, social artwork, links, disclosure and contact integration.')
