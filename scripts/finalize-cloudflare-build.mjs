import { copyFileSync, rmSync } from 'node:fs';

// Workers handles all redirects in cloudflare-entry. Wrangler reads _redirects
// as metadata even when .assetsignore excludes it from the uploaded assets.
rmSync(new URL('../dist/_redirects', import.meta.url), { force: true });

// /certificati/* bypasses the Worker. Keep links in previously downloaded CVs valid.
const certificates = new URL('../dist/certificati/', import.meta.url);
copyFileSync(
  new URL('5 Cisco NetAcad - NDG Linux Unhatched.pdf', certificates),
  new URL('5 Cisco NetCAD - NDG Linux Unchained.pdf', certificates),
);
