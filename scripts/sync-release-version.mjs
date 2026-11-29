#!/usr/bin/env node
import { chmodSync, lstatSync, mkdirSync, mkdtempSync, readFileSync, renameSync, rmSync, rmdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';

const semver = /^(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$/;

function isVersion(value) {
  if (typeof value !== 'string') return false;
  const match = semver.exec(value);
  return match?.[0] === value && !match[1]?.split('.').some((part) => /^0\d+$/.test(part));
}

function isObject(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function readManifest(path) {
  const target = resolve(path);
  const stat = lstatSync(target);
  if (!stat.isFile()) throw new Error(`${path}: expected a regular file`);
  const original = readFileSync(target);
  let text;
  let data;
  try {
    text = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(original);
    data = JSON.parse(text);
  } catch {
    throw new Error(`${path}: expected valid UTF-8 JSON`);
  }
  if (!isObject(data)) throw new Error(`${path}: expected a JSON object`);
  return { path, target, mode: stat.mode & 0o777, original, text, data };
}

function marketplacePluginIndex(plugin, marketplace) {
  const { name } = plugin.data;
  if (typeof name !== 'string' || !name.trim()) {
    throw new Error(`${plugin.path}: expected a plugin name`);
  }
  const { plugins } = marketplace.data;
  if (!Array.isArray(plugins) || plugins.some((item) => !isObject(item) || typeof item.name !== 'string' || !item.name.trim())) {
    throw new Error(`${marketplace.path}: expected a plugins array with named entries`);
  }
  const index = plugins.findIndex((item) => item.name === name);
  if (index === -1 || index !== plugins.findLastIndex((item) => item.name === name)) {
    throw new Error(`${marketplace.path}: expected exactly one plugins entry named ${JSON.stringify(name)}`);
  }
  return index;
}

// JSON.parse validates the syntax. Walk its tokens to locate only the selected
// string values, so unrelated bytes, indentation and line endings stay intact.
function versionEdits({ path, text, data }, fields, version) {
  const targets = new Set(fields.map((field) => JSON.stringify(field)));
  const tokens = text.matchAll(/"(?:\\.|[^"\\])*"|[{}\[\],:]|[^\s{}\[\],:"]+/g);
  const edits = new Map();
  let next = tokens.next().value;

  function take() {
    const current = next;
    next = tokens.next().value;
    return current;
  }

  function visit(field) {
    const token = take();
    const [value] = token;
    const key = JSON.stringify(field);
    if (targets.has(key)) {
      if (edits.has(key)) throw new Error(`${path}: ambiguous version field ${field.join('.')}`);
      edits.set(key, token);
    }
    if (value === '{') {
      while (next[0] !== '}') {
        const property = JSON.parse(take()[0]);
        take(); // Colon.
        visit([...field, property]);
        if (next[0] === ',') take();
      }
      take(); // End of object.
    } else if (value === '[') {
      let index = 0;
      while (next[0] !== ']') {
        visit([...field, index++]);
        if (next[0] === ',') take();
      }
      take(); // End of array.
    }
  }

  for (const field of fields) {
    const label = field.join('.').replace('..', '[""].');
    if (!isVersion(field.reduce((value, part) => value?.[part], data))) {
      throw new Error(`${path}: expected a semantic version at ${label}`);
    }
  }

  visit([]);
  if (edits.size !== fields.length) throw new Error(`${path}: could not locate the requested version fields`);
  const replacement = JSON.stringify(version);
  let updated = text;
  for (const token of [...edits.values()].sort((a, b) => b.index - a.index)) {
    if (JSON.parse(token[0]) === version) continue;
    updated = updated.slice(0, token.index) + replacement + updated.slice(token.index + token[0].length);
  }
  return updated;
}

function planUpdates(version, skillOnly) {
  const skill = readManifest('skill.json');
  const plugin = readManifest('.claude-plugin/plugin.json');
  const marketplace = readManifest('.claude-plugin/marketplace.json');
  const index = marketplacePluginIndex(plugin, marketplace);
  const manifests = [
    [skill, [['version']]],
    [plugin, [['version']]],
    [marketplace, [['metadata', 'version'], ['plugins', index, 'version']]],
  ];
  if (!skillOnly) {
    manifests.push(
      [readManifest('cli/package.json'), [['version']]],
      [readManifest('cli/package-lock.json'), [['version'], ['packages', '', 'version']]],
    );
  }
  return manifests.map(([manifest, fields]) => ({
    ...manifest,
    updated: versionEdits(manifest, fields, version),
  }));
}

function writeUpdates(updates) {
  const lock = resolve('.release-version.lock');
  mkdirSync(lock);
  const staged = [];
  const replaced = [];

  try {
    // Another invocation may have finished between preflight and lock acquisition.
    for (const update of updates) {
      if (!readFileSync(update.target).equals(update.original)) {
        throw new Error(`${update.path}: changed during validation; rerun version sync`);
      }
    }

    for (const { target, mode, original, text, updated } of updates) {
      if (text === updated) continue;
      const directory = mkdtempSync(join(dirname(target), '.release-version-'));
      const entry = { target, directory, backup: join(directory, 'original'), next: join(directory, 'updated') };
      staged.push(entry);
      writeFileSync(entry.backup, original);
      writeFileSync(entry.next, updated);
      chmodSync(entry.backup, mode);
      chmodSync(entry.next, mode);
    }

    for (const entry of staged) {
      renameSync(entry.next, entry.target);
      replaced.push(entry);
    }
  } catch (error) {
    for (const entry of replaced.reverse()) {
      try {
        renameSync(entry.backup, entry.target);
      } catch (rollbackError) {
        entry.keepBackup = true;
        console.error(`Could not restore ${entry.target}: ${rollbackError.message}. Original retained at ${entry.backup}`);
      }
    }
    throw error;
  } finally {
    for (const entry of staged) {
      if (entry.keepBackup) continue;
      try {
        rmSync(entry.directory, { recursive: true, force: true });
      } catch (error) {
        console.error(`Could not remove staging directory ${entry.directory}: ${error.message}`);
      }
    }
    try {
      rmdirSync(lock);
    } catch (error) {
      console.error(`Could not remove version sync lock ${lock}: ${error.message}`);
    }
  }
}

const [first, second, ...extra] = process.argv.slice(2);
const skillOnly = first === '--skill-only';
const version = skillOnly ? second : first;
if (!version || extra.length || (!skillOnly && second !== undefined)) {
  console.error('Usage: node scripts/sync-release-version.mjs <version>');
  process.exitCode = 1;
} else {
  try {
    if (!isVersion(version)) throw new Error(`Invalid release version: ${JSON.stringify(version)}`);
    writeUpdates(planUpdates(version, skillOnly));
    console.log(skillOnly
      ? `Synced release version ${version} across skill, plugin, and marketplace manifests.`
      : `Synced release version ${version} across skill, plugin, marketplace, and CLI manifests.`);
  } catch (error) {
    console.error(`Release version sync failed: ${error.message}`);
    process.exitCode = 1;
  }
}
