import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdir, readFile, readdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

// These entries are copied package inputs. Compare the installed bytes to the
// supplied inputs before using their original digests in the frozen manifest.
const copiedInputs = new Map([
  ['scripts/palette.py', 'ff4ad9ea86bbbe7218a8d95474a8d95480cab4df5fc15de86ee2cdf97c295ddd'],
  ['scripts/design_system.py', 'a59975b6a7934cd026f0aee4601e1cceee31958433d9f29ace6b84929c4233e5'],
  ['scripts/site_dashboard_projects.py', 'a739e2eeca5917c2b709fda77481b0dc1e915313f42e740eb85964639cf7b2d9'],
  // The dashboard transport fix must also reach installed copies.
  ['scripts/site_dashboard.py', '6c7ce9d327ca2cd369cd0b5649c1ef007dee5aca8acfe33c3d1b355850aa8b97'],
  ['scripts/core.py', '8bc447fc3f1bcd250c4365424ca2280ccd90f48203537bb4a5427e1d2e58eed3'],
  // P2-C03 changed search behavior deliberately. The installer copies the runtime script exactly.
  ['scripts/template_preset_collection_controls.py', '43436fcbccc95c5231a856c0940bbab368bc04e4f4706a2ddbbb73434dd08743'],
  // P2-C04 changed the bundled renderer's failure status.
  ['skills/design/scripts/cip/render-html.py', '1cbf931a13869b4fd9ad9b0c54cc3ca9c4a9b2dd7c0a26e9baa5f254c5e146da'],
  // P2-C08 changed conflicting-mode diagnostics.
  ['scripts/search.py', '7a5a163a5eee0e04d4f554cff963c7fca96b5089cd87941b2e7e19fcaae90bae'],
  // P2-C10 made icon discovery independent of the optional provider.
  ['skills/design/scripts/icon/generate.py', 'c75f1d63858e8f062c811e8e60f4abcf14388bf4378f1dc34c7d91f7cb49305f'],
  // Hyphenated queries such as "bar-chart" route by their parts again, as before upstream's whole-word matching.
  ['skills/design-system/scripts/slide_search_core.py', 'ad0d2db746d1f09e90f2f644e6e011ffe13c927c98548f2eba66daffed292670'],
]);
const installedSkills = '.amazonq/skills/';
const installPrefix = `${installedSkills}ui-ux-pro-max/`;
const hash = (bytes) => createHash('sha256').update(bytes).digest('hex');

// Exercise the compiled public command. Confine every write to the project
// fixture and make any unexpected outbound request fail the test.
export async function collectCliBaseline(packagePath, project) {
  await mkdir(project, { recursive: true });
  const bin = join(packagePath, 'dist', 'index.js');
  const preload = join(packagePath, 'baseline-preload.mjs');
  await writeFile(preload, `
import prompts from 'prompts';

const mode = process.env.UIPRO_BASELINE_FIXTURE;
const version = process.env.UIPRO_BASELINE_VERSION;
if (mode === 'remove' || mode === 'cancel') prompts.inject([mode === 'remove']);

globalThis.fetch = async (input) => {
  const url = new URL(input);
  const base = 'https://api.github.com/repos/nextlevelbuilder/ui-ux-pro-max-skill/releases';
  if (url.href === base) {
    if (mode === 'empty') return Response.json([]);
    if (mode === 'rate-limit') return new Response('', { status: 429 });
    if (mode === 'versions') return Response.json([
      { tag_name: 'v9.1.0', published_at: '2026-01-01T00:00:00Z' },
      { tag_name: 'v8.2.0', published_at: '2025-12-30T00:00:00Z' },
    ]);
  }
  if (url.href === base + '/latest') {
    if (mode === 'current') return Response.json({ tag_name: 'v' + version });
    if (mode === 'unpackaged') return Response.json({ tag_name: 'preview' });
    if (mode === 'update-error') return new Response('', { status: 503, statusText: 'Unavailable' });
  }
  throw new Error('Unexpected network request in baseline test');
};
`);
  const { version } = JSON.parse(await readFile(join(packagePath, 'package.json'), 'utf8'));
  const normalize = (value) => value.replaceAll('\r\n', '\n').replaceAll('\\', '/')
    .replaceAll(project.replaceAll('\\', '/'), '<PROJECT>')
    .replace(/(v9\.1\.0|v8\.2\.0) \([^)]+\)/g, '$1 (<DATE>)')
    .split('\n')
    .map((line) => line.trimEnd().replace(/^[-✔✖⚠√×‼ℹ𝑖i]\s+(?=[A-Z])/, ''))
    .filter((line) => line.trim());
  const run = (mode, ...args) => {
    const env = { ...process.env, CI: 'true', NO_COLOR: '1', TZ: 'UTC',
      UIPRO_BASELINE_FIXTURE: mode, UIPRO_BASELINE_VERSION: version };
    // Real credentials are irrelevant to controlled response fixtures.
    for (const key of ['GITHUB_TOKEN', 'UI_PRO_MAX_GITHUB_TOKEN', 'FORCE_COLOR']) delete env[key];
    const result = spawnSync(process.execPath, ['--import', pathToFileURL(preload).href, bin, ...args], {
      cwd: project, encoding: 'utf8', env, stdio: ['ignore', 'pipe', 'pipe'], timeout: 30000,
    });
    if (result.error) throw result.error;
    assert.equal(result.signal, null);
    return { exit: result.status, stdout: normalize(result.stdout), stderr: normalize(result.stderr) };
  };

  const manifest = async (directory) => {
    const files = [];
    const content = createHash('sha256');
    async function visit(root, base) {
      const entries = (await readdir(root, { withFileTypes: true }))
        .sort((left, right) => left.name < right.name ? -1 : left.name > right.name ? 1 : 0);
      for (const entry of entries) {
        const relative = base + entry.name;
        const entryPath = join(root, entry.name);
        if (entry.isDirectory()) {
          if (relative.startsWith(installedSkills)) {
            assert.notEqual(entry.name, 'tests', relative + ' leaked into the install');
          }
          await visit(entryPath, relative + '/');
        } else {
          const raw = await readFile(entryPath);
          // Text is compared with LF endings, so a Windows (CRLF) checkout and a Linux checkout hash alike.
          const bytes = /\.(?:md|csv|txt|py|json|html|css|js|cjs|sh|mjs)$/i.test(entry.name)
            ? Buffer.from(raw.toString('utf8').replaceAll('\r\n', '\n')) : raw;
          const packagedPath = relative.startsWith(installPrefix)
            ? relative.slice(installPrefix.length)
            : relative.startsWith(installedSkills) ? `skills/${relative.slice(installedSkills.length)}` : '';
          const frozenDigest = copiedInputs.get(packagedPath);
          if (frozenDigest) {
            const packaged = await readFile(join(packagePath, 'assets', packagedPath));
            assert.deepEqual(raw, packaged, relative + ' differs from its bundled input');
          }
          files.push(relative);
          content.update(relative + '\0');
          content.update(Buffer.from(frozenDigest ?? hash(bytes), 'hex'));
        }
      }
    }
    await visit(directory, '');
    return { count: files.length, hash: content.digest('hex'), roots: [...new Set(files.map((file) => file.split('/')[0]))] };
  };

  await writeFile(join(project, 'keep.txt'), 'keep fixture data\n');
  const before = await manifest(project);
  const cases = {
    help: run('disabled', '--help'),
    version: run('disabled', '--version'),
    invalid: Object.fromEntries(['init', 'update', 'uninstall'].map((command) =>
      [command, run('disabled', command, '--ai', 'baseline-missing')])),
    unknown: run('disabled', 'baseline-missing'),
    dryRun: run('disabled', 'init', '--ai', 'amazonq', '--dry-run'),
  };
  cases.dryRunFiles = await manifest(project);
  assert.deepEqual(cases.dryRunFiles, before);

  cases.init = run('disabled', 'init', '--ai', 'amazonq');
  assert.equal(cases.init.exit, 0, JSON.stringify(cases.init));
  cases.installed = await manifest(project);
  const skill = join(project, '.amazonq', 'rules', 'ui-ux-pro-max.md');
  await writeFile(skill, 'Older installed skill\n');
  cases.skip = run('disabled', 'init', '--ai', 'amazonq', '--dry-run');
  cases.previousSkill = await readFile(skill, 'utf8');
  cases.update = run('current', 'update', '--ai', 'amazonq');
  cases.updated = await manifest(project);
  cases.uninstallCancelled = run('cancel', 'uninstall', '--ai', 'amazonq');
  cases.cancelledFiles = await manifest(project);
  cases.uninstall = run('remove', 'uninstall', '--ai', 'amazonq');
  cases.removed = await manifest(project);
  cases.versions = run('versions', 'versions');
  cases.emptyVersions = run('empty', 'versions');
  cases.rateLimit = run('rate-limit', 'versions');
  cases.unpackedUpdate = run('unpackaged', 'update', '--ai', 'amazonq');
  cases.updateFailure = run('update-error', 'update', '--ai', 'amazonq');
  return cases;
}
