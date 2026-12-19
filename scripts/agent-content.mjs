import { mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import TurndownService from 'turndown';
import { gfm } from 'turndown-plugin-gfm';

const turndown = new TurndownService({ headingStyle: 'atx', codeBlockStyle: 'fenced', bulletListMarker: '-' });
turndown.use(gfm);
turndown.addRule('omitInterface', {
  filter: (node) =>
    ['SCRIPT', 'STYLE', 'SVG', 'BUTTON', 'FORM', 'INPUT', 'TEXTAREA'].includes(node.nodeName.toUpperCase()) ||
    node.getAttribute('aria-hidden') === 'true' || node.hasAttribute('hidden'),
  replacement: () => '',
});

export function pageMarkdown(html) {
  const canonical = html.match(/<link\b[^>]*rel="canonical"[^>]*href="([^"]+)"/i)?.[1];
  if (!canonical) return null;
  const main = html.match(/<main\b[^>]*>([\s\S]*?)<\/main>/i)?.[1];
  if (!main) throw new Error(`Missing main content: ${canonical}`);
  const title = turndown.turndown(html.match(/<title>([\s\S]*?)<\/title>/i)?.[1] ?? '');
  const lang = html.match(/<html\b[^>]*lang="([^"]+)"/i)?.[1];
  const pathname = new URL(canonical).pathname;
  const filename = pathname === '/' ? 'index.md' : `${pathname.slice(1)}.md`;
  const content = main.replace(/(<pre\b[^>]*\bdata-language="([^"]+)"[^>]*>\s*<code)>/g, '$1 class="language-$2">');
  const markdown = `---\ntitle: ${JSON.stringify(title)}\nlanguage: ${JSON.stringify(lang)}\nurl: ${JSON.stringify(canonical)}\n---\n\n${turndown.turndown(content)}\n`;
  return { pathname, filename, markdown };
}

function* htmlFiles(dir) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) yield* htmlFiles(file);
    else if (entry.name === 'index.html' || entry.name === '404.html') yield file;
  }
}

export default function agentContent() {
  const pages = [];
  // Astro swaps pages within the original document, so its CSP must cover
  // every route. Scripts inserted downstream of the build have no matching hash.
  const hashes = new Set();
  let clientDirectory;
  return {
    name: 'agent-content',
    hooks: {
      'astro:config:done': ({ config }) => {
        const routing = JSON.parse(readFileSync(new URL('../site-routing.json', import.meta.url), 'utf8'));
        routing.redirects.push(...Object.entries(config.redirects).map(([source, destination]) => ({
          source: source.replace(/\[\.\.\.\w+\]/g, ':path*'),
          destination: (typeof destination === 'string' ? destination : destination.destination).replace(/\[\.\.\.\w+\]/g, ':path*'),
          status: typeof destination === 'string' ? 301 : destination.status ?? 301,
        })));
        const generatedDirectory = new URL('../.astro/', import.meta.url);
        mkdirSync(generatedDirectory, { recursive: true });
        writeFileSync(new URL('cloudflare-routing.json', generatedDirectory), `${JSON.stringify(routing)}\n`);
      },
      'astro:build:generated': ({ dir, logger }) => {
        clientDirectory = dir;
        pages.length = 0;
        hashes.clear();
        for (const file of htmlFiles(fileURLToPath(dir))) {
          const html = readFileSync(file, 'utf8');
          for (const [, attrs, code] of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) {
            if (!code.trim() || attrs.includes('application/ld+json')) continue;
            const hash = createHash('sha256').update(code.replace(/\r\n?/g, '\n')).digest('base64');
            hashes.add(`'sha256-${hash}'`);
          }
          const page = pageMarkdown(html);
          if (!page) continue;
          const destination = new URL(page.filename, dir);
          mkdirSync(new URL('.', destination), { recursive: true });
          writeFileSync(destination, page.markdown);
          pages.push(page);
        }
        logger.info(`Generated ${pages.length} Markdown pages`);
      },
      'astro:build:done': () => {
        const routing = JSON.parse(readFileSync(new URL('../site-routing.json', import.meta.url), 'utf8'));
        const policy = [
          "script-src 'self'", ...hashes,
          'https://www.googletagmanager.com/gtag/js', 'https://www.clarity.ms/tag/',
          'https://scripts.clarity.ms', 'https://static.cloudflareinsights.com',
        ].join(' ');
        if (!hashes.size || policy.length > 1950) throw new Error('Invalid Cloudflare script policy size');
        routing.headers.find(rule => rule.source === '/(.*)').headers.push({
          key: 'Content-Security-Policy', value: policy,
        });
        const headersFile = routing.headers.map(({ source, headers }) => [
          source.replaceAll('(.*)', '*'),
          ...headers.map(({ key, value }) => `  ${key}: ${value}`),
        ].join('\n')).join('\n\n');
        writeFileSync(new URL('_headers', clientDirectory), `${headersFile}\n`);
      },
    },
  };
}
