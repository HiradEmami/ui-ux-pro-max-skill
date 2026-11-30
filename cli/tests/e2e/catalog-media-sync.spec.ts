import { expect, test } from '@playwright/test';
import { spawnSync } from 'node:child_process';
import { copyFile, mkdir, readFile, readdir, unlink, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';

test('catalog JPEGs sync and report byte drift in both mirrors', async ({}, testInfo) => {
  const root = testInfo.outputPath('repo');
  const source = 'src/ui-ux-pro-max';
  const media = 'scripts/template_media';
  const mirrors = [
    { root: 'cli/assets', label: 'scripts' },
    { root: '.claude/skills/ui-ux-pro-max', label: '.claude/skills/ui-ux-pro-max/scripts' },
  ];
  const jpeg = Buffer.from([0xff, 0xd8, 0xff, 0x00, 0x0d, 0x0a, 0xff, 0xd9]);
  const changed = Buffer.from(jpeg);
  // A UTF-8 file hash would mistake these distinct bytes for the same replacement character.
  changed[0] = 0xfe;

  async function write(relative: string, content: string | Buffer) {
    const path = join(root, relative);
    await mkdir(dirname(path), { recursive: true });
    await writeFile(path, content);
  }

  const script = join(root, 'cli/scripts/sync-assets.mjs');
  await mkdir(dirname(script), { recursive: true });
  await copyFile(new URL('../../scripts/sync-assets.mjs', import.meta.url), script);
  await write(`${source}/data/styles.csv`, 'Style\r\nExample\r\n');
  await write(`${source}/templates/base.md`, '# Template\n');
  await write(`${source}/${media}/README.md`, '# Catalog media\r\n');
  await write(`${source}/${media}/cover.jpg`, jpeg);
  await write(`${source}/${media}/detail.jpeg`, jpeg);
  await write(`${source}/${media}/nested/excluded.jpg`, jpeg);
  await write(`${source}/scripts/excluded.jpg`, jpeg);
  await write(`${source}/scripts/.coverage`, jpeg);
  for (const name of ['banner-design', 'brand', 'design', 'design-system', 'slides', 'ui-styling']) {
    await write(`.claude/skills/${name}/SKILL.md`, '# Skill\n');
  }
  await write('.claude/skills/design/template_media/excluded.jpg', jpeg);
  await write('.claude/skills/design/scripts/tests/coverage-ui.json', '{"fixture":true}\n');
  await write('.claude/skills/ui-styling/scripts/.coverage', jpeg);
  await write('.claude/skills/ui-styling/scripts/tests/coverage-ui.json', '{}\n');
  await write('.claude/skills/ui-styling/scripts/tests/fixture.json', '{"fixture":true}\n');

  function sync(expectedStatus: number, ...args: string[]) {
    const result = spawnSync(process.execPath, [script, ...args], {
      cwd: root, encoding: 'utf8', timeout: 10_000,
    });
    expect(result.error).toBeUndefined();
    expect(result.status, result.stdout + result.stderr).toBe(expectedStatus);
    return result.stderr;
  }

  sync(0);
  for (const mirror of mirrors) {
    const mediaPath = join(root, mirror.root, media);
    expect((await readdir(mediaPath)).sort()).toEqual(['README.md', 'cover.jpg', 'detail.jpeg']);
    expect(await readFile(join(mediaPath, 'cover.jpg'))).toEqual(jpeg);
    expect(await readFile(join(mediaPath, 'detail.jpeg'))).toEqual(jpeg);
    expect(await readFile(join(mediaPath, 'README.md'), 'utf8')).toBe('# Catalog media\n');
    expect(await readdir(join(root, mirror.root, 'scripts'))).toEqual(['template_media']);
  }
  expect((await readdir(join(root, 'cli/assets/skills/design'))).sort()).toEqual(['SKILL.md', 'scripts']);
  expect(await readdir(join(root, 'cli/assets/skills/design/scripts/tests'))).toEqual(['coverage-ui.json']);
  expect(await readdir(join(root, 'cli/assets/skills/ui-styling/scripts'))).toEqual(['tests']);
  expect(await readdir(join(root, 'cli/assets/skills/ui-styling/scripts/tests'))).toEqual(['fixture.json']);
  sync(0, '--check');

  for (const mirror of mirrors) {
    await unlink(join(root, mirror.root, media, 'cover.jpg'));
    await write(`${mirror.root}/${media}/detail.jpeg`, changed);
  }
  const drift = sync(1, '--check');
  for (const { label } of mirrors) {
    expect(drift).toContain(`missing asset file: ${label}/template_media/cover.jpg`);
    expect(drift).toContain(`stale asset file: ${label}/template_media/detail.jpeg`);
  }

  sync(0);
  sync(0, '--check');
  for (const mirror of mirrors) {
    expect(await readFile(join(root, mirror.root, media, 'cover.jpg'))).toEqual(jpeg);
    expect(await readFile(join(root, mirror.root, media, 'detail.jpeg'))).toEqual(jpeg);
  }
});
