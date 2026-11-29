import assert from 'node:assert/strict';

export async function assertGalleryClipboard(browser, origin) {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
  try {
    const page = await context.newPage();
    await page.clock.install();
    await page.addInitScript(() => {
      const fixture = { mode: 'denied', writes: [], pending: [], cleared: 0 };
      window.clipboardFixture = fixture;
      Object.defineProperty(navigator, 'clipboard', {
        value: { writeText(value) {
          fixture.writes.push(value);
          if (fixture.mode === 'pending') {
            return new Promise((resolve, reject) => fixture.pending.push({ resolve, reject }));
          }
          if (fixture.mode === 'denied') return Promise.reject(new DOMException('Denied', 'NotAllowedError'));
          return Promise.resolve();
        } },
      });

      // Track feedback timer cancellations, including cleanup when the dialog closes.
      const startTimer = window.setTimeout.bind(window);
      const clearTimer = window.clearTimeout.bind(window);
      const feedbackTimers = new Set();
      window.setTimeout = (callback, delay, ...args) => {
        const timer = startTimer(callback, delay, ...args);
        if (delay === 2000) feedbackTimers.add(timer);
        return timer;
      };
      window.clearTimeout = (timer) => {
        if (feedbackTimers.delete(timer)) fixture.cleared++;
        clearTimer(timer);
      };
    });
    const errors = [];
    page.on('pageerror', (error) => errors.push(error.message));
    await page.route('**/*', (route) => new URL(route.request().url()).origin === origin
      ? route.continue() : route.abort());
    await page.goto(origin, { waitUntil: 'networkidle' });
    const opener = page.getByRole('heading', { level: 3 }).first().getByRole('button');
    const dialog = page.getByRole('dialog');
    await opener.press('Enter');
    await dialog.waitFor();

    const status = (text) => dialog.getByRole('status').filter({ hasText: text });
    const code = await dialog.locator('pre').first().textContent();
    const copyCode = dialog.getByRole('button', { name: 'Copy CSS/Technical', exact: true });
    const manualCode = dialog.getByRole('textbox', { name: 'Code to copy' });
    await copyCode.press('Enter');
    await status('Could not copy automatically.').waitFor();
    assert.equal(await manualCode.inputValue(), code);
    await page.keyboard.press('Tab');
    assert.deepEqual(await manualCode.evaluate((input) => [
      document.activeElement === input, input.readOnly, input.selectionStart, input.selectionEnd,
    ]), [true, true, 0, code.length]);

    const swatches = dialog.getByRole('button', { name: /^Copy #/ });
    const first = swatches.first();
    const second = swatches.nth(1);
    const color = (await first.getAttribute('aria-label')).slice('Copy '.length);
    const secondColor = (await second.getAttribute('aria-label')).slice('Copy '.length);
    const manualColor = dialog.getByRole('textbox', { name: 'Color to copy' });
    await first.press('Enter');
    await manualColor.waitFor();
    assert.equal(await manualColor.inputValue(), color);
    await manualColor.focus();
    assert.equal(await manualColor.evaluate((input) => input.selectionEnd), color.length);

    const copied = status('Copied to clipboard.');
    await page.evaluate(() => { window.clipboardFixture.mode = 'success'; });
    await copyCode.press('Enter');
    await copied.waitFor();
    await page.clock.runFor(1200);
    await copyCode.press('Enter');
    await copied.waitFor();
    await page.clock.runFor(900);
    assert.equal(await copied.count(), 1, 'the older timer cleared the newer copy status');
    await page.clock.runFor(1200);
    await copied.waitFor({ state: 'detached' });

    await page.evaluate(() => { window.clipboardFixture.mode = 'pending'; });
    await first.press('Enter');
    await second.press('Enter');
    await page.evaluate(() => {
      const { pending } = window.clipboardFixture;
      pending[1].resolve();
      pending[0].reject(new DOMException('Denied', 'NotAllowedError'));
    });
    await copied.waitFor();
    assert.equal(await manualColor.count(), 0, 'the older request replaced the newer copy status');
    assert.deepEqual(await page.evaluate(() => window.clipboardFixture.writes), [code, color, code, code, color, secondColor]);

    const cleared = await page.evaluate(() => window.clipboardFixture.cleared);
    await page.keyboard.press('Escape');
    await dialog.waitFor({ state: 'detached' });
    await page.waitForFunction((before) => window.clipboardFixture.cleared > before, cleared);
    await opener.press('Enter');
    await dialog.waitFor();
    await page.clock.runFor(2200);
    assert.equal(await copied.count(), 0);
    assert.equal(await manualColor.count(), 0);
    assert.deepEqual(errors, []);
  } finally {
    await context.close();
  }
}
