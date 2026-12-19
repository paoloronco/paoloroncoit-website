// Optional local step for new certificates: node --experimental-strip-types scripts/render-certificate-previews.mjs
// Commit the previews with their PDFs so the production build does not need Poppler.
import { execFileSync } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';
import { certificateEntries } from '../content/site/certificate-assets.ts';

const directory = new URL('../public/certificati/', import.meta.url);
mkdirSync(new URL('preview/', directory), { recursive: true });

for (const { assets, preview } of certificateEntries) {
  if (!preview) continue;
  const file = assets.find(asset => asset.type === 'pdf')?.file;
  if (!file) throw new Error(`Missing PDF for ${preview}`);
  const png = execFileSync('pdftoppm', [
    '-f', '1', '-l', '1', '-singlefile', '-scale-to', '340', '-png',
    fileURLToPath(new URL(encodeURIComponent(file), directory)),
  ]);
  await sharp(png).webp({ quality: 84 }).toFile(fileURLToPath(new URL('preview/' + preview, directory)));
}
