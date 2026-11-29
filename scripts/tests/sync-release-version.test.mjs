import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, statSync, unlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const updater = fileURLToPath(new URL('../sync-release-version.mjs', import.meta.url));
const initial = '1.2.3';
const release = '2.7.0-beta.1+build.9';

function manifests(version) {
  return {
    'skill.json': `{
	"name": "fixture",
	"description": "Café 東京",
	"nested": {"version":"1.2.3"},
	"version" : "${version}"
}
`.replaceAll('\n', '\r\n'),
    '.claude-plugin/plugin.json': `{"name":"fixture", "version":"${version}"}\n`,
    '.claude-plugin/marketplace.json': `{
  "metadata": {"details":{"version":"1.2.3"}, "version":"${version}"},
  "plugins": [
    {"name":"unrelated", "version":"1.2.3"},
    {"name":"fixture", "nested":{"version":"1.2.3"}, "version":"${version}"},
    {"name":"another", "version":"1.2.3"}
  ]
}
`,
    'cli/package.json': `{"name":"fixture-cli", "version":"${version}"}\n`,
    'cli/package-lock.json': `{
  "packages": {
    "node_modules/dependency": {"version":"1.2.3"},
    "": {"name":"fixture-cli", "version":"${version}"}
  },
  "name": "fixture-cli",
  "version": "${version}"
}
 `,
  };
}

function fixture(t) {
  const root = mkdtempSync(join(tmpdir(), 'uipro-release-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));

  for (const [path, text] of Object.entries(manifests(initial))) {
    const file = join(root, path);
    mkdirSync(dirname(file), { recursive: true });
    writeFileSync(file, text);
  }
  return root;
}

function update(root, args, nodeArgs = []) {
  const result = spawnSync(process.execPath, [...nodeArgs, updater, ...args], {
    cwd: root, encoding: 'utf8', timeout: 10_000,
  });
  assert.ifError(result.error);
  return result;
}

function snapshot(root) {
  return readdirSync(root, { recursive: true })
    .sort()
    .map((entry) => {
      const file = join(root, entry);
      return [entry, statSync(file).isFile() ? readFileSync(file) : null];
    });
}

test('updates only the release fields and preserves all other bytes', (t) => {
  const root = fixture(t);
  const before = snapshot(root);
  const result = update(root, [release]);
  assert.equal(result.status, 0, result.stderr);
  const expected = manifests(release);
  const changed = before.map(([path, content]) => [
    path, content === null ? null : Buffer.from(expected[path.replaceAll('\\', '/')]),
  ]);
  assert.deepEqual(snapshot(root), changed);
});

test('rejects invalid release inputs before changing any manifests', async (t) => {
  const cases = [
    ['invalid requested version', () => {}, '2.0.0-01'],
    ['missing first manifest', (root) => unlinkSync(join(root, 'skill.json'))],
    ['missing package lock', (root) => unlinkSync(join(root, 'cli/package-lock.json'))],
    ['invalid package lock JSON', (root) => writeFileSync(join(root, 'cli/package-lock.json'), '{')],
    ['missing root lock version', (root) => {
      writeFileSync(join(root, 'cli/package-lock.json'), '{"version":"1.2.3","packages":{"":{}}}');
    }],
    ['duplicate top-level version field', (root) => {
      writeFileSync(join(root, 'cli/package.json'), '{"version":"1.2.3","version":"1.2.3"}');
    }],
    ['invalid marketplace metadata version', (root) => {
      const file = join(root, '.claude-plugin/marketplace.json');
      const data = JSON.parse(readFileSync(file));
      data.metadata.version = 123;
      writeFileSync(file, JSON.stringify(data));
    }],
    ['missing matching marketplace plugin', (root) => {
      const file = join(root, '.claude-plugin/marketplace.json');
      const data = JSON.parse(readFileSync(file));
      data.plugins[1].name = 'different';
      writeFileSync(file, JSON.stringify(data));
    }],
    ['ambiguous matching marketplace plugin', (root) => {
      const file = join(root, '.claude-plugin/marketplace.json');
      const data = JSON.parse(readFileSync(file));
      data.plugins[2].name = 'fixture';
      writeFileSync(file, JSON.stringify(data));
    }],
  ];

  for (const [name, modify, version = release] of cases) {
    await t.test(name, (step) => {
      const root = fixture(step);
      modify(root);
      const before = snapshot(root);
      const result = update(root, [version]);
      assert.equal(result.status, 1, result.stderr || result.stdout);
      assert.deepEqual(snapshot(root), before);
    });
  }
});

test('skill-only mode selects the same fields without opening the CLI manifests', (t) => {
  const root = fixture(t);
  const lock = join(root, 'cli/package-lock.json');
  const cli = join(root, 'cli/package.json');
  unlinkSync(lock);
  writeFileSync(cli, 'not valid JSON');

  const result = update(root, ['--skill-only', release]);
  assert.equal(result.status, 0, result.stderr);
  const expected = manifests(release);
  assert.equal(readFileSync(join(root, 'skill.json'), 'utf8'), expected['skill.json']);
  assert.equal(readFileSync(join(root, '.claude-plugin/plugin.json'), 'utf8'), expected['.claude-plugin/plugin.json']);
  assert.equal(readFileSync(join(root, '.claude-plugin/marketplace.json'), 'utf8'), expected['.claude-plugin/marketplace.json']);
  assert.equal(readFileSync(cli, 'utf8'), 'not valid JSON');
  assert.deepEqual(readdirSync(join(root, 'cli')), ['package.json']);
});

test('does not write while another updater holds the workspace lock', (t) => {
  const root = fixture(t);
  mkdirSync(join(root, '.release-version.lock'));
  const before = snapshot(root);

  const result = update(root, [release]);
  assert.equal(result.status, 1, result.stderr || result.stdout);
  assert.match(result.stderr, /\.release-version\.lock/);
  assert.deepEqual(snapshot(root), before);
});

test('restores every original and removes staging files if a replacement fails', (t) => {
  const root = fixture(t);
  const preload = join(root, 'fail-replacement.cjs');
  writeFileSync(preload, `
const fs = require('node:fs');
const { resolve } = require('node:path');
const { syncBuiltinESMExports } = require('node:module');
const originalRename = fs.renameSync;
let injected = false;
fs.renameSync = (from, to) => {
  if (!injected && resolve(to) === resolve('cli/package.json')) {
    injected = true;
    const read = (path) => JSON.parse(fs.readFileSync(path));
    const versions = [
      read('skill.json').version,
      read('.claude-plugin/plugin.json').version,
      read('.claude-plugin/marketplace.json').plugins[1].version,
      read('cli/package.json').version,
    ];
    process.stderr.write('versions at fault: ' + versions.join(', ') + '\\n');
    throw Object.assign(new Error('simulated release replacement failure'), { code: 'EACCES' });
  }
  return originalRename(from, to);
};
syncBuiltinESMExports();
`);

  const before = snapshot(root);
  const result = update(root, [release], ['--require', preload]);
  assert.equal(result.status, 1, result.stderr || result.stdout);
  const versionsAtFault = [release, release, release, initial].join(', ');
  assert.ok(result.stderr.includes(`versions at fault: ${versionsAtFault}`), result.stderr);
  assert.ok(result.stderr.includes('simulated release replacement failure'), result.stderr);
  assert.deepEqual(snapshot(root), before);
});
