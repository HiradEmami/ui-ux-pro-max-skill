import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { createServer } from 'node:net';
import { resolve } from 'node:path';
import test from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { assertGalleryClipboard } from './gallery-clipboard-cases.mjs';

const expected = JSON.parse(await readFile(new URL('./refactor-gallery-browser.json', import.meta.url), 'utf8'));

async function launchBrowser() {
  const localPlaywright = fileURLToPath(new URL('../../cli/node_modules/playwright/index.mjs', import.meta.url));
  const playwright = process.env.UIPRO_REFACTOR_PLAYWRIGHT_PATH || localPlaywright;
  const { chromium } = await import(pathToFileURL(resolve(playwright)).href);
  return chromium.launch({ executablePath: process.env.UIPRO_BASELINE_BROWSER });
}

async function assertThemeToggle(browser, origin) {
  for (const [system, saved] of [['light'], ['dark'], ['light', 'dark'], ['dark', 'light']]) {
    const initial = saved ?? system;
    const next = initial === 'dark' ? 'light' : 'dark';
    const context = await browser.newContext({ colorScheme: system });
    try {
      if (saved) await context.addInitScript((preference) => {
        if (localStorage.getItem('theme') === null) localStorage.setItem('theme', preference);
      }, saved);
      const page = await context.newPage();
      const errors = [];
      page.on('pageerror', (error) => errors.push(error.message));
      page.on('console', (message) => {
        if (message.type() === 'error' && /hydrat|server HTML|did not match/i.test(message.text())) errors.push(message.text());
      });
      const label = (theme) => `Switch to ${theme} mode`;
      const state = () => page.evaluate(() => ({
        dark: document.documentElement.classList.contains('dark'),
        saved: localStorage.getItem('theme'),
      }));

      await page.goto(origin);
      // Wait for hydration through either button so a wrong initial action fails immediately.
      await page.getByRole('button', { name: /^Switch to (light|dark) mode$/ }).waitFor();
      const action = page.getByRole('button', { name: label(next) });
      assert.equal(await action.count(), 1, `Wrong action for system ${system}, saved ${saved ?? 'none'}`);
      assert.deepEqual(await state(), { dark: initial === 'dark', saved: saved ?? null });
      const iconBefore = await action.locator('svg path').getAttribute('d');
      await action.click();
      const reverseAction = page.getByRole('button', { name: label(initial) });
      await reverseAction.waitFor();
      await page.waitForFunction((theme) => document.documentElement.classList.contains(theme), next);
      assert.notEqual(await reverseAction.locator('svg path').getAttribute('d'), iconBefore);
      assert.deepEqual(await state(), { dark: next === 'dark', saved: next });

      await page.reload();
      await reverseAction.waitFor();
      assert.deepEqual(await state(), { dark: next === 'dark', saved: next });
      assert.deepEqual(errors, [], `Hydration errors for system ${system}, saved ${saved ?? 'none'}`);
    } finally {
      await context.close();
    }
  }
}

test('gallery preserves the catalog and keyboard workflow in Chromium', { timeout: 95_000 }, async () => {
  const root = process.env.UIPRO_REFACTOR_GALLERY_ROOT;
  assert.ok(root, 'Set UIPRO_REFACTOR_GALLERY_ROOT to the isolated gallery package with installed dependencies.');
  const listener = createServer();
  await new Promise((resolve) => listener.listen(0, '127.0.0.1', resolve));
  const port = listener.address().port;
  await new Promise((resolve, reject) => listener.close((error) => error ? reject(error) : resolve()));
  const origin = 'http://127.0.0.1:' + port;
  const next = spawn(process.execPath, ['node_modules/next/dist/bin/next', 'dev', '-H', '127.0.0.1', '-p', String(port)], {
    cwd: root,
    env: { ...process.env, NEXT_TELEMETRY_DISABLED: '1' },
    windowsHide: true,
  });
  let startupOutput = '';
  const captureOutput = (value) => { startupOutput = (startupOutput + value).slice(-6000); };
  next.stdout.on('data', captureOutput);
  next.stderr.on('data', captureOutput);
  let browser;
  try {
    const start = Date.now();
    let loaded;
    while (!loaded && !next.exitCode && Date.now() - start < 45000) {
      try {
        loaded = await fetch(origin, { signal: AbortSignal.timeout(35000) });
      } catch {
        await new Promise((resolve) => setTimeout(resolve, 200));
      }
    }
    assert.equal(loaded?.status, 200, startupOutput);
    const ssr = await loaded.text();
    assert.match(ssr, /Style Gallery/);
    assert.doesNotMatch(ssr, /<button[^>]+aria-label="Switch to (?:light|dark) mode"/);
    browser = await launchBrowser();
    await assertThemeToggle(browser, origin);
    const page = await browser.newPage({ viewport: { width: 390, height: 844 }, colorScheme: 'light' });
    const errors = [];
    page.on('pageerror', (error) => errors.push(error.message));
    await page.route('**/*', (route) => new URL(route.request().url()).origin === origin
      ? route.continue() : route.abort());
    await page.goto(origin, { waitUntil: 'networkidle' });
    const summary = page.getByText(/^Showing .* styles$/);
    const heading = page.getByRole('heading', { level: 3 });
    const status = page.getByRole('group', { name: 'Status filter' });
    const capture = async () => ({
      summary: (await summary.textContent()).replace(/\s+/g, ' ').trim(),
      names: await heading.allTextContents(),
      activeStatus: await status.getByRole('button', { pressed: true }).textContent(),
    });
    const initial = await capture();
    const supplementalButton = status.getByRole('button', { name: 'supplemental', exact: true });
    await supplementalButton.click();
    await page.waitForFunction(() => document.querySelector('[aria-label="Status filter"] [aria-pressed="true"]')?.textContent === 'supplemental');
    const supplemental = await capture();
    const deprecatedButton = status.getByRole('button', { name: 'deprecated', exact: true });
    await deprecatedButton.click();
    await page.waitForFunction(() => document.querySelector('[aria-label="Status filter"] [aria-pressed="true"]')?.textContent === 'deprecated');
    const deprecated = await capture();
    const search = page.getByPlaceholder('Search styles...');
    await search.fill('no-baseline-style-match');
    const empty = page.getByText('No styles match your filters.');
    await empty.waitFor();
    const emptyMessage = await empty.textContent();
    await page.getByRole('button', { name: 'Clear all filters' }).first().click();
    await page.waitForFunction(() => document.querySelector('[aria-label="Status filter"] [aria-pressed="true"]')?.textContent === 'active');
    const afterClear = await capture();
    const selected = heading.first().getByRole('button');
    await selected.focus();
    await page.keyboard.press('Enter');
    const dialog = page.getByRole('dialog');
    await dialog.waitFor();
    await page.waitForFunction(() => document.activeElement?.textContent?.trim() === 'Close');
    const opened = {
      dialogTitle: await dialog.getByRole('heading', { level: 2 }).textContent(),
      modal: await dialog.getAttribute('aria-modal'),
      focused: await page.evaluate(() => document.activeElement?.textContent?.trim()),
    };
    await page.keyboard.press('Escape');
    await dialog.waitFor({ state: 'hidden' });
    const focusReturned = await selected.evaluate((element) => document.activeElement === element);
    const width = await page.evaluate(() => ({ scroll: document.documentElement.scrollWidth, viewport: innerWidth }));
    const missingStatus = (await fetch(origin + '/phase1-nonexistent-route')).status;
    const results = { initial, supplemental, deprecated, emptyMessage, afterClear, opened, focusReturned, width, missingStatus, errors };
    assert.deepEqual(results, expected);
    await assertGalleryClipboard(browser, origin);
  } finally {
    await browser?.close();
    next.kill();
  }
});

test('tracked pet preview preserves its mobile document and navigation', { timeout: 20_000 }, async () => {
  const galleryRoot = process.env.UIPRO_REFACTOR_GALLERY_ROOT;
  assert.ok(galleryRoot, 'Set UIPRO_REFACTOR_GALLERY_ROOT to the isolated gallery package.');
  const demo = pathToFileURL(resolve(galleryRoot, '../preview/xiaomaomi-app.html')).href;
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
    await page.route('**/*', (route) => route.request().url().startsWith('file:') ? route.continue() : route.abort());
    await page.goto(demo);
    const found = await page.evaluate(() => {
      const labels = (selector) => [...document.querySelectorAll(selector)].map((node) => node.textContent.trim());
      return {
        language: document.documentElement.lang,
        title: document.title,
        headings: labels('main h1, main h2'),
        actions: labels('.quick-actions a'),
        tabs: labels('.bottom-nav a'),
        activeTab: labels('.bottom-nav a[aria-current="page"]'),
        horizontalOverflow: document.documentElement.scrollWidth > innerWidth,
      };
    });
    assert.deepEqual(found, {
      language: 'zh-CN',
      title: '小猫咪 - 萌宠日常',
      headings: ['喵小橘', '今日待办', '今日动态'],
      actions: ['喂食', '玩耍', '健康'],
      tabs: ['首页', '日记', '发现', '我的'],
      activeTab: ['首页'],
      horizontalOverflow: false,
    });
  } finally {
    await browser.close();
  }
});
