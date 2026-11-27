import { spawnSync } from 'node:child_process';

const build = spawnSync(process.execPath, [process.env.npm_execpath, 'run', 'build'], {
  stdio: 'inherit',
  env: { ...process.env, DEPLOY_TARGET: 'cloudflare' },
});
if (build.error) throw build.error;
process.exit(build.status ?? 1);
