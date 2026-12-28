const assert = require('node:assert/strict');
const cases = require('./service-exercise-additions.json');
const {descriptions} = require('./service-descriptions.json');
assert.equal(Object.keys(cases).length, 10);
for (const [slug, addition] of Object.entries(cases)) {
  assert(Object.hasOwn(descriptions, '/services/' + slug), slug);
  assert.match(addition, /^[^<>]+ — .+[.?]$/u);
  assert.doesNotMatch(addition, /https?:|@|\$1,500|four reports/i);
}
assert.match(cases['security-assessments'], /\$1,495 Level 1A assessment provides one integrated SalCAPA™ report after qualified review and issue/);
assert.match(cases['incident-response'], /diversion/);
assert.match(cases['business-continuity'], /supplier outage/i);
console.log('10 service additions checked against the published service catalog.');
