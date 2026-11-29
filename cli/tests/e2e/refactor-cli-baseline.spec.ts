import { expect, test } from '@playwright/test';
import { spawnSync } from 'node:child_process';
import { copyFile, mkdir, readFile, symlink } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { collectCliBaseline } from '../fixtures/refactor-cli-probe.mjs';

const cli = fileURLToPath(new URL('../../', import.meta.url));

test('compiled installer preserves its CLI and filesystem contract', async ({}, testInfo) => {
  testInfo.setTimeout(60_000);
  const packageDir = testInfo.outputPath('package');
  await mkdir(packageDir, { recursive: true });
  const linkType = process.platform === 'win32' ? 'junction' : 'dir';
  await symlink(join(cli, 'node_modules'), join(packageDir, 'node_modules'), linkType);
  await symlink(join(cli, 'assets'), join(packageDir, 'assets'), linkType);
  await copyFile(join(cli, 'package.json'), join(packageDir, 'package.json'));

  // Use the normal TypeScript fallback's compiler with an isolated output
  // directory. This also exercises the unbundled runtime dependency layout.
  const build = spawnSync(process.execPath, [
    join(cli, 'node_modules', 'typescript', 'bin', 'tsc'),
    '--project', join(cli, 'tsconfig.json'),
    '--outDir', join(packageDir, 'dist'),
  ], { cwd: cli, encoding: 'utf8', timeout: 35_000 });
  expect(build.error).toBeUndefined();
  expect(build.status, build.stdout + build.stderr).toBe(0);

  const expected = JSON.parse(await readFile(
    new URL('../fixtures/refactor-cli-baseline.json', import.meta.url), 'utf8',
  ));
  const actual = await collectCliBaseline(packageDir, testInfo.outputPath('project'));
  expect(actual).toEqual(expected);
});
