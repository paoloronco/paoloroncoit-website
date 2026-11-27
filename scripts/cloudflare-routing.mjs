// Site redirects, response headers and HTML/Markdown negotiation on Cloudflare.
const markdownAccept = /(?:^|,)\s*text\/markdown\s*(?:;[^,]*)?(?=,|$)/ig;

export function acceptsMarkdown(value) {
  return [...value.matchAll(markdownAccept)].some(([range]) => {
    const quality = range.match(/;\s*q\s*=\s*([\d.]+)/i);
    return !quality || Number(quality[1]) > 0;
  });
}

export function redirectFor(pathname, redirects) {
  for (const rule of redirects) {
    let remainder = '';
    if (rule.source.endsWith('/:path*')) {
      const prefix = rule.source.slice(0, -'/:path*'.length);
      if (pathname !== prefix && !pathname.startsWith(`${prefix}/`)) continue;
      remainder = pathname.slice(prefix.length).replace(/^\//, '');
    } else if (rule.source !== pathname) continue;
    return {
      pathname: rule.destination.replace(':path*', remainder).replace(/\/$/, '') || '/',
      status: rule.status ?? (rule.permanent ? 308 : 307),
    };
  }
}

export function createSiteHandler(render, routing) {
  return async function fetch(request, env, context) {
    const url = new URL(request.url);
    const pathname = url.pathname === '/' ? '/' : url.pathname.replace(/\/+$/, '');
    const redirect = redirectFor(pathname, routing.redirects ?? []);
    let response;
    if (url.hostname === 'www.paoloronco.it') {
      url.hostname = 'paoloronco.it';
      response = Response.redirect(url, 308);
    } else if (redirect || pathname !== url.pathname) {
      url.pathname = redirect?.pathname ?? pathname;
      response = Response.redirect(url, redirect?.status ?? 308);
    } else {
      response = await render(request, env, context);
      const canNegotiate = ['GET', 'HEAD'].includes(request.method) && !pathname.startsWith('/api/')
        && acceptsMarkdown(request.headers.get('accept') ?? '')
        && /text\/html/i.test(response.headers.get('content-type') ?? '')
        && [200, 404].includes(response.status);
      if (canNegotiate) {
        const markdownUrl = new URL(request.url);
        markdownUrl.pathname = response.status === 404 ? '/404.md' : pathname === '/' ? '/index.md' : `${pathname}.md`;
        const markdown = await env.ASSETS.fetch(new Request(markdownUrl, { method: request.method }));
        if (markdown.ok) {
          response = new Response(markdown.body, { status: response.status, headers: markdown.headers });
          response.headers.set('Content-Type', 'text/markdown; charset=utf-8');
        }
      }
    }

    const headers = new Headers(response.headers);
    for (const rule of routing.headers ?? []) {
      if (new RegExp(`^${rule.source}$`).test(pathname)) {
        for (const { key, value } of rule.headers) {
          if (key.toLowerCase() === 'vary') {
            const values = [...new Set(`${headers.get(key) ?? ''},${value}`.split(',').map((item) => item.trim()).filter(Boolean))];
            headers.set(key, values.join(', '));
          } else headers.set(key, value);
        }
      }
    }
    if (pathname.endsWith('.md') && response.ok) headers.set('Content-Type', 'text/markdown; charset=utf-8');
    if (!['paoloronco.it', 'www.paoloronco.it'].includes(url.hostname)) headers.set('X-Robots-Tag', 'noindex');
    return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
  };
}
