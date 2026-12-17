import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { acceptsMarkdown, createSiteHandler } from './cloudflare-routing.mjs';

const routing = JSON.parse(readFileSync(new URL('../site-routing.json', import.meta.url), 'utf8'));
routing.redirects.push({ source: '/work/:path*', destination: '/projects/:path*', status: 301 });
const files = new Map([
  ['/index.md', '# Italiano'], ['/en.md', '# English'], ['/404.md', '# Missing'],
  ['/writing/article.md', '# Article'],
]);
const env = { ASSETS: { fetch: async (request) => {
  const body = files.get(new URL(request.url).pathname);
  return new Response(request.method === 'HEAD' ? null : body, { status: body ? 200 : 404 });
} } };
const render = async (request) => {
  const { pathname } = new URL(request.url);
  if (pathname.startsWith('/api/')) return new Response('{"files":[]}', { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=300' } });
  if (pathname === '/robots.txt') return new Response('User-agent: *', { headers: { 'Content-Type': 'text/plain' } });
  if (pathname.endsWith('.md')) return env.ASSETS.fetch(request);
  return new Response(request.method === 'HEAD' ? null : '<main>HTML</main>', {
    status: pathname === '/missing' ? 404 : 200,
    headers: { 'Content-Type': 'text/html; charset=utf-8', Vary: 'Origin' },
  });
};
const handler = createSiteHandler(render, routing);
const get = (pathname, accept = 'text/html', method = 'GET') => handler(new Request(`https://test.paoloronco.it${pathname}`, { method, headers: { Accept: accept } }), env, {});

test('Markdown quality and media type exclusions survive the Cloudflare migration', () => {
  for (const accept of ['text/markdown', 'TEXT/MARKDOWN', 'text/html, text/markdown;q=0.8', 'text/markdown;q=0, text/markdown;q=0.5']) assert.ok(acceptsMarkdown(accept), accept);
  for (const accept of ['', '*/*', 'text/markdownx', 'application/json; profile="text/markdown"', 'text/markdown;q=0', 'text/markdown; charset=utf-8; Q=0.000']) assert.ok(!acceptsMarkdown(accept), accept);
});

test('HTML, Markdown, HEAD and custom 404 preserve language, status and discovery', async () => {
  for (const [pathname, body, status] of [['/', '# Italiano', 200], ['/en', '# English', 200], ['/writing/article', '# Article', 200], ['/missing', '# Missing', 404]]) {
    const response = await get(pathname, 'text/markdown');
    assert.equal(response.status, status);
    assert.match(response.headers.get('content-type'), /text\/markdown/);
    assert.equal(await response.text(), body);
    assert.match(response.headers.get('vary'), /Accept/);
    assert.match(response.headers.get('link'), /api-catalog/);
    assert.equal(response.headers.get('x-robots-tag'), 'noindex');
    const head = await get(pathname, 'text/markdown', 'HEAD');
    assert.equal(head.status, status);
    assert.equal(await head.text(), '');
  }
  const html = await get('/en', 'text/markdown;q=0, text/html');
  assert.match(html.headers.get('content-type'), /text\/html/);
  assert.equal(html.headers.get('vary'), 'Origin, Accept');
  assert.match((await get('/writing/article.md')).headers.get('content-type'), /text\/markdown/);
});

test('API and non-HTML assets keep their response types despite Accept: text/markdown', async () => {
  const api = await get('/api/terminal/writings.json?lang=en', 'text/markdown');
  assert.match(api.headers.get('content-type'), /application\/json/);
  assert.equal(api.headers.get('cache-control'), 'public, max-age=300');
  assert.deepEqual(await api.json(), { files: [] });
  assert.match((await get('/robots.txt', 'text/markdown')).headers.get('content-type'), /text\/plain/);
});

test('Migration redirects and slash redirects retain query strings on the current host', async () => {
  for (const [source, destination] of [
    ['/category', '/writing'], ['/category/security?q=1', '/writing?q=1'], ['/en/tag/cloud', '/en/writing'],
    ['/portfolio/project', '/projects'], ['/docs/cert.pdf', '/certificati/cert.pdf'],
    ['/certificati/5%20Cisco%20NetCAD%20-%20NDG%20Linux%20Unchained.pdf',
      '/certificati/5%20Cisco%20NetAcad%20-%20NDG%20Linux%20Unhatched.pdf'],
    ['/en/docs/cert.pdf', '/certificati/cert.pdf'], ['/en/docs', '/en/certifications'], ['/en/?q=1', '/en?q=1'],
  ]) {
    const response = await get(source, 'text/markdown');
    assert.equal(response.status, 308, source);
    assert.equal(response.headers.get('location'), `https://test.paoloronco.it${destination}`, source);
  }
  assert.equal((await get('/category-other')).status, 200);
  const work = await get('/work/orbitpage?lang=en');
  assert.equal(work.status, 301);
  assert.equal(work.headers.get('location'), 'https://test.paoloronco.it/projects/orbitpage?lang=en');
});

test('The production domain is indexable and www redirects preserve paths, queries and methods', async () => {
  const production = await handler(new Request('https://paoloronco.it/'), env, {});
  assert.equal(production.status, 200);
  assert.equal(production.headers.get('x-robots-tag'), null);
  for (const method of ['GET', 'HEAD', 'POST']) {
    const response = await handler(new Request('https://www.paoloronco.it/en/writing/article?utm_source=test', { method }), env, {});
    assert.equal(response.status, 308);
    assert.equal(response.headers.get('location'), 'https://paoloronco.it/en/writing/article?utm_source=test');
  }
});
