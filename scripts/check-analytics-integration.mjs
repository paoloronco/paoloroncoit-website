import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const mode = process.argv[2];
assert.ok(['enabled', 'disabled'].includes(mode), 'Usage: node scripts/check-analytics-integration.mjs <enabled|disabled>');
const policy = readFileSync('dist/_headers', 'utf8').match(/^\s*Content-Security-Policy: (.+)$/m)?.[1];
assert.ok(policy?.startsWith("script-src 'self'") && !policy.includes("'unsafe-inline'"));
assert.ok(!policy.includes('googletagmanager.com/gtm.js'));

for (const path of ['index.html', 'en/index.html', '404.html', 'skills/index.html']) {
  const html = readFileSync('dist/' + path, 'utf8');
  assert.doesNotMatch(html, /termly.io\/resource-blocker|<script[^>]+src="https:\/\/(?:www\.)?(?:googletagmanager\.com|clarity\.ms)/i);
  assert.match(html, /data-cookie-preferences/);
  assert.equal(html.includes('data-google="G-TEST123456"'), mode === 'enabled');
  assert.equal(html.includes('data-clarity="claritytestid"'), mode === 'enabled');
  if (mode === 'disabled') assert.doesNotMatch(html, /data-(google|clarity)=".+?"/);
  for (const [, attrs, code] of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) {
    if (!code.trim() || attrs.includes('application/ld+json')) continue;
    const hash = createHash('sha256').update(code.replace(/\r\n?/g, '\n')).digest('base64');
    assert.ok(policy.includes(`'sha256-${hash}'`), `Missing inline script hash in ${path}`);
  }
}

const script = readFileSync('src/components/Analytics.astro', 'utf8').match(/<script is:inline>([\s\S]*?)<\/script>/)[1];
function simulate(saved, blocked = false) {
  const events = {};
  const scripts = [];
  const policies = [];
  let reloads = 0;
  let stored = JSON.stringify(saved);
  const localStorage = {
    getItem() { if (blocked) throw Error(); return stored; },
    setItem(_, value) { if (blocked) throw Error(); stored = value; },
  };
  const button = choice => ({ dataset: { choice }, addEventListener(_, fn) { this.click = fn; } });
  const yes = button('yes'), no = button('no');
  const banner = {
    dataset: { google: 'G-TEST123456', clarity: 'claritytestid' },
    querySelectorAll: () => [yes, no],
  };
  const addEventListener = (name, fn) => { events[name] = fn; };
  const window = { addEventListener };
  const document = {
    cookie: '', addEventListener, getElementById: () => banner, querySelector: () => ({ addEventListener }),
    createElement: () => ({}), head: { appendChild: element => {
      if (element.httpEquiv === 'Content-Security-Policy') policies.push(element.content);
      else scripts.push(element.src);
    } },
  };
  const location = { reload() { reloads++; } };
  class ResizeObserver { disconnect() {} observe() {} }
  vm.runInNewContext(script, { document, window, location, localStorage, ResizeObserver });
  events['astro:page-load']();
  return { window, scripts, policies, yes, no, banner, events, get reloads() { return reloads; } };
}

const time = Date.now();
for (const state of [undefined, {}, { allowed: false, time }, { allowed: 'true', time },
  { allowed: true, time: 0 }, { allowed: true, time: time + 86400000 }]) {
  assert.equal(simulate(state).scripts.length, 0);
}
const blocked = simulate(undefined, true);
blocked.yes.click();
assert.equal(blocked.scripts.length, 0);
assert.equal(simulate({ allowed: true, time }).scripts.length, 2);
const session = simulate();
assert.equal(session.banner.hidden, false);
session.no.click();
assert.equal(session.policies.length, 0);
session.events['astro:page-load']();
assert.equal(session.banner.hidden, true);
assert.equal(session.scripts.length, 0);
session.yes.click();
session.events['astro:page-load']();
session.yes.click();
assert.deepEqual(session.scripts, ['https://www.googletagmanager.com/gtag/js?id=G-TEST123456', 'https://www.clarity.ms/tag/claritytestid']);
assert.equal(session.window.clarity.q.at(-1)[1].analytics_Storage, 'granted');
assert.equal(session.window.dataLayer[0][2].ad_storage, 'denied');
session.no.click();
assert.equal(session.window['ga-disable-G-TEST123456'], true);
assert.equal(session.window.clarity.q.at(-1)[1].analytics_Storage, 'denied');
assert.match(session.policies[0], /connect-src 'self'; img-src 'self' data:/);
assert.equal(session.reloads, 1);
console.log(`Analytics integration check passed (${mode}).`);
