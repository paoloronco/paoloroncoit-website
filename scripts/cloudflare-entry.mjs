import { App } from 'astro/app';
import { handle } from '@astrojs/cloudflare/handler';
import routing from '../.astro/cloudflare-routing.json';
import { createSiteHandler } from './cloudflare-routing.mjs';

export function createExports(manifest) {
  const app = new App(manifest);
  return {
    default: {
      fetch: createSiteHandler((request, env, context) => handle(manifest, app, request, env, context), routing),
    },
  };
}
