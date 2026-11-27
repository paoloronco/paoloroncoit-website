import { rmSync } from 'node:fs';

// Workers handles all redirects in cloudflare-entry. Wrangler reads _redirects
// as metadata even when .assetsignore excludes it from the uploaded assets.
rmSync(new URL('../dist/_redirects', import.meta.url), { force: true });
