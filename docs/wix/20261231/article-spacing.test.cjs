'use strict'
// node article-spacing.test.cjs
// Check the actual Wix fragment. A release must preserve the prior About behavior.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const digest = s => require('node:crypto').createHash('sha256').update(s).digest('hex')
const source = n => fs.readFileSync(path.join(__dirname,'about-links-r'+n+'.html'),'utf8').replace(/\r/g,'')
const previous = source(2), next = source(3)
const rules = next.slice(previous.length)
let count = 0
const verify = (ok, message) => {assert.ok(ok, message); count++}
verify(digest(previous) === 'a3d7fa1ed23db12666c3eb8d190bf863231655d45ddab866b69c9164e6884d2a','verified About source')
verify(next.startsWith(previous),'preserve the exact article links and reading position logic')
verify(/^<style>\n[^<]+\n<\/style>\n$/.test(rules),'one stylesheet only')
verify(digest(rules) === '6a3ee20fb0f055a0e7d2d1142a04299e2a820daebe31fdad27b171db364b98fe','reviewed additions only')
verify(!/url\s*\(|@(?:import|font-face)|expression\s*\(|behavior\s*:/i.test(rules),'no requests or code')
verify(!/\b(?:display:\s*none|visibility:|opacity:|position:|overflow:|pointer-events:)|margin[^:]*:\s*-/i.test(rules),'keep content and controls reachable')
verify(!/(?:form|password|input|textarea|iframe\s*\{|\bfooter\b|#customer-comments|mtuj4j8g|nav\s*\{)/i.test(rules.replace(/transform:/g,'')),'keep forms, footer and About unchanged')
const css = rules.replace(/\/\*[\s\S]*?\*\//g,'').replace(/<\/?style>/g,'').trim()
verify(/^@media screen \{[^@]+\}$/.test(css),'screen only')
const selectors = Array.from(css.slice(css.indexOf('{')+1,-1).matchAll(/([^{}]+)\{([^{}]+)\}/g))
verify(selectors.length >= 20 && selectors.every(m => /(^|\s)main\s/.test(m[1]) && m[1].includes('comp-')),'scoped article rules')
verify(css.includes(':only-child:empty)') && css.includes('wedge-3"]:empty'),'preserve occupied sections')
verify(selectors.filter(m => /display:\s*contents/.test(m[2])).length === 1 &&
  selectors.some(m => m[1].includes('body.device-mobile-optimized main #comp-mttiei37 > h1[role="presentation"]:nth-child(n+9):nth-child(-n+19):not(:has(') && m[2].includes('display:contents')),'narrow phone illustration exception')
verify(css.includes('min-height:44px') && css.includes('max-width:100%') && css.includes('white-space:normal'),'allow wrapping and tapping')
verify(selectors.filter(m => m[1].includes(':focus-visible') && m[2].includes('outline:3px solid')).length === 2,'keyboard emphasis')
for (const [article, back] of [['mtj4er5b11','mtlmwni0'],['mtj4a73h9','mtlmw4dg'],['mtj4li44','mtlmxpya'],
  ['mtj43xlp6','mtlmt6aa'],['mtj4i7tl5','mtlmx9o7'],['mtj4osma2','mtlmy9r9']]) {
  verify(css.includes('#comp-'+article) && css.includes('#comp-'+back),'industry article and return link')
}
verify(!css.includes('text-decoration:underline') && css.includes('content:""') &&
  css.includes('href="https://www.salus.solutions/how-salus-works"'),'recognizable next link without extra text')
assert.equal(count,20)
console.log(count+' article spacing tests passed')
