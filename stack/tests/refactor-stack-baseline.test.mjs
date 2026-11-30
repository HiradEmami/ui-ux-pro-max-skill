import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdir, mkdtemp, readdir, readFile, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

function run(command, args, cwd, extraEnv = {}) {
  return new Promise((resolveCommand, reject) => {
    const child = spawn(command, args, { cwd, env: { ...process.env, ...extraEnv }, windowsHide: true });
    let stdout = '';
    let stderr = '';
    child.stdout.on('data', (chunk) => { stdout += chunk; });
    child.stderr.on('data', (chunk) => { stderr += chunk; });
    const timer = setTimeout(() => child.kill(), 35_000);
    child.on('error', (error) => { clearTimeout(timer); reject(error); });
    child.on('close', (exit) => {
      clearTimeout(timer);
      resolveCommand({ exit, stdout: stdout.replaceAll('\r\n', '\n'), stderr: stderr.replaceAll('\r\n', '\n') });
    });
  });
}

test('website stack setup and audit preserve their public contract', { timeout: 90_000 }, async () => {
  const stackRoot = process.env.UIPRO_REFACTOR_STACK_ROOT;
  assert.ok(stackRoot, 'Set UIPRO_REFACTOR_STACK_ROOT to the isolated stack package with Playwright installed.');
  const scratch = await mkdtemp(join(tmpdir(), 'uipro-stack-baseline-'));
  const setupRoot = join(scratch, 'setup');
  await mkdir(setupRoot);
  const args = [
    '-c',
    [
      'npm() { printf "npm"; printf " <%s>" "$@"; printf "\\n"; [ "$UIPRO_SETUP_CASE" = required_failure ] && return 9; return 0; }',
      'npx() { printf "npx"; printf " <%s>" "$@"; printf "\\n"; [ "$UIPRO_SETUP_CASE" = optional_failure ] && return 7; return 0; }',
      'export -f npm npx',
      'bash "$1"',
    ].join('\n'),
    '_',
    join(stackRoot, 'scripts', 'setup.sh').replaceAll('\\', '/'),
  ];
  const setupCases = {};
  for (const scenario of ['success', 'optional_failure', 'required_failure']) {
    const result = await run(process.env.UIPRO_REFACTOR_BASH || 'bash', args, setupRoot, { UIPRO_SETUP_CASE: scenario });
    setupCases[scenario] = {
      exit: result.exit,
      stdout: result.stdout.replace(/\x1b\[[0-9;]*m/g, '').trim().split('\n'),
      stderr: result.stderr,
    };
  }

  const good = '<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Fixture</title></head><body><main><h1>Fixture title</h1></main></body></html>';
  const bad = '<!doctype html><html><head><meta charset="UTF-8"><title>Fixture</title></head><body><main><p>Missing headings and metadata</p></main></body></html>';
  const badPath = join(scratch, 'findings.html');
  await writeFile(badPath, bad);
  const server = createServer((_, response) => response.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }).end(good));
  await new Promise((start) => server.listen(0, '127.0.0.1', start));
  const url = 'http://127.0.0.1:' + server.address().port;
  const auditScript = join(stackRoot, 'scripts', 'design-audit.mjs');
  const audit = {};
  try {
    audit.missingInput = await run(process.execPath, [auditScript], scratch);
    for (const [key, flag, value] of [['url', '--url', url], ['file', '--file', badPath]]) {
      const out = join(scratch, key);
      const result = await run(process.execPath, [auditScript, flag, value, '--out', out], scratch);
      const report = JSON.parse(await readFile(join(out, 'report.json'), 'utf8'));
      audit[key] = {
        exit: result.exit,
        mode: new URL(report.target).protocol,
        findings: report.findings,
        consoleErrors: report.consoleErrors,
        images: (await readdir(join(out, 'screenshots'))).sort(),
      };
    }
  } finally {
    await new Promise((done) => server.close(done));
  }

  const expected = JSON.parse(await readFile(new URL('./refactor-stack-baseline.json', import.meta.url), 'utf8'));
  assert.deepEqual({ setupCases, audit }, expected);
});

test('website audit checks browser Tab stops and computed accessible names', { timeout: 90_000 }, async () => {
  const stackRoot = process.env.UIPRO_REFACTOR_STACK_ROOT;
  assert.ok(stackRoot, 'Set UIPRO_REFACTOR_STACK_ROOT to the isolated stack package with Playwright installed.');
  const scratch = await mkdtemp(join(tmpdir(), 'uipro-stack-accessibility-'));
  const auditScript = join(stackRoot, 'scripts', 'design-audit.mjs');
  const fixtures = {
    labelled: `
      <div hidden><button class="no-focus"></button></div>
      <div inert><button class="no-focus"></button></div>
      <button disabled class="no-focus">Unavailable</button>
      <fieldset disabled><button class="no-focus">Unavailable group option</button></fieldset>
      <button tabindex="-1" class="no-focus">Programmatic target</button>
      <details><summary>More actions</summary><button class="no-focus"></button></details>
      <button aria-labelledby="action object"></button>
      <span id="action">Save</span> <span id="object" hidden>draft</span>
      <label for="email">Email</label><input id="email" type="email">
      <div class="focus-group"><button class="no-focus">Group focus indicator</button></div>
    `,
    findings: `
      <button class="transparent-ring">Transparent focus ring</button>
      <button aria-labelledby="missing"><span aria-hidden="true">Decorative icon</span></button>
      <input>
      ${Array.from({ length: 25 }, (_, i) => `<button>Control ${i + 1}</button>`).join('')}
      <button class="no-focus">Outside the sample</button>
      <button class="static-shadow" tabindex="1">First Tab stop despite markup order</button>
    `,
  };

  for (const [scenario, body] of Object.entries(fixtures)) {
    const file = join(scratch, scenario + '.html');
    const out = join(scratch, scenario);
    await writeFile(file, `<!doctype html><html lang="en"><head><meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1"><title>Audit fixture</title>
      <style>
        button, input { display: block; min-height: 44px; min-width: 44px; }
        :focus-visible { outline: 2px solid #123456; }
        .no-focus, .no-focus:focus-visible, .static-shadow:focus-visible { outline: none; }
        .focus-group:focus-within { box-shadow: inset 0 0 0 2px #123456; }
        .static-shadow { box-shadow: 0 0 2px #123456; }
        .transparent-ring:focus-visible { outline-color: transparent; }
      </style></head><body><main><h1>Audit fixture</h1>${body}</main></body></html>`);
    const result = await run(process.execPath, [auditScript, '--file', file, '--out', out], scratch);
    const report = JSON.parse(await readFile(join(out, 'report.json'), 'utf8'));
    assert.equal(result.stderr, '');
    assert.equal(result.exit, scenario === 'labelled' ? 0 : 2);
    assert.deepEqual(report.consoleErrors, []);
    assert.deepEqual(report.findings.filter(({ severity }) => severity === 'high'), scenario === 'labelled' ? [] : [
      { severity: 'high', check: 'focus-visible', message: '2/25 sampled interactive elements show no visible focus indicator.',
        viewports: ['mobile-360', 'mobile-390', 'tablet-768', 'laptop-1024', 'desktop-1440', 'wide-1920'] },
      { severity: 'high', check: 'accessible-name', message: '2 controls have no accessible name.',
        viewports: ['mobile-360', 'mobile-390', 'tablet-768', 'laptop-1024', 'desktop-1440', 'wide-1920'] },
    ]);
  }
});
