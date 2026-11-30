import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import test from "node:test";

import { DEFAULT_FILTERS, filterStyles, getUniqueValues } from "./filterStyles";
import { parseStylesCSV } from "./parseStyles";

const headers = [
  "Status", "Style Category", "No", "Style ID", "Aliases", "Parent Style ID",
  "Replacement Domain", "Replacement ID", "Preferred Mode", "Type", "Keywords", "Primary Colors",
  "Secondary Colors", "Effects & Animation", "Best For", "Do Not Use For",
  "Light Mode ✓", "Dark Mode ✓", "Performance", "Accessibility",
  "Mobile-Friendly", "Conversion-Focused", "Framework Compatibility", "Era/Origin",
  "Complexity", "AI Prompt Keywords", "CSS/Technical Keywords",
  "Implementation Checklist", "Design System Variables",
];

function row(status: string, id: string, replacement = ""): string {
  const values: Record<string, string> = {
    Status: status, "Style Category": id, No: status === "active" ? "1" : "2",
    "Style ID": id, Aliases: `${id}-alias`, "Replacement Domain": replacement,
    "Replacement ID": replacement ? "Hero + CTA" : "", Type: "General",
    Keywords: "clean", "Primary Colors": "#ffffff", "Secondary Colors": "#000000",
    "CSS/Technical Keywords": "display: grid", Complexity: "Low",
  };
  return headers.map((header) => JSON.stringify(values[header] || "")).join(",");
}

test("parses taxonomy fields by header name", () => {
  const styles = parseStylesCSV([
    headers.join(","),
    row("deprecated", "legacy-layout", "landing"),
  ].join("\n"));
  assert.equal(styles[0].styleId, "legacy-layout");
  assert.equal(styles[0].status, "deprecated");
  assert.equal(styles[0].replacementDomain, "landing");
  assert.equal(styles[0].replacementId, "Hero + CTA");
});

test("gallery defaults to active and exposes explicit status views", () => {
  const styles = parseStylesCSV([
    headers.join(","),
    row("active", "active-style"),
    row("supplemental", "candidate-style"),
    row("deprecated", "legacy-style", "landing"),
  ].join("\n"));
  assert.deepEqual(filterStyles(styles, DEFAULT_FILTERS).map((s) => s.styleId), [
    "active-style",
  ]);
  assert.deepEqual(
    filterStyles(styles, { ...DEFAULT_FILTERS, status: "supplemental" }).map(
      (style) => style.styleId
    ),
    ["candidate-style"],
  );
  assert.equal(filterStyles(styles, { ...DEFAULT_FILTERS, status: "" }).length, 3);
});

test("parser rejects missing or unknown status", () => {
  assert.throws(
    () => parseStylesCSV([headers.join(","), row("", "missing-status")].join("\n")),
    /Unknown or missing style status/,
  );
  assert.throws(
    () => parseStylesCSV([headers.join(","), row("draft", "draft-style")].join("\n")),
    /Unknown or missing style status/,
  );
});

test("parses quoted multiline fields as one record", () => {
  const multiline = row("active", "multiline-style").replace(
    '"clean"',
    '"clean\nlayered"',
  );
  const styles = parseStylesCSV([headers.join(","), multiline].join("\r\n"));
  assert.equal(styles.length, 1);
  assert.equal(styles[0].keywords, "clean\nlayered");
});

test("release baseline preserves real catalog sizes, order and filtering", () => {
  const styles = parseStylesCSV(readFileSync(join(process.cwd(), "data", "styles.csv"), "utf8"));
  const summary = (rows: typeof styles) => ({
    count: rows.length,
    names: createHash("sha256").update(JSON.stringify(rows.map((style) => style.styleCategory))).digest("hex"),
  });
  const select = (status: string) => filterStyles(styles, { ...DEFAULT_FILTERS, status });
  assert.deepEqual({
    all: summary(styles),
    active: summary(select("active")),
    supplemental: summary(select("supplemental")),
    deprecated: summary(select("deprecated")),
    alias: filterStyles(styles, { ...DEFAULT_FILTERS, search: "SWISS" }).map((style) => style.styleId),
    missing: filterStyles(styles, { ...DEFAULT_FILTERS, search: "no-baseline-style-match" }).map((style) => style.styleId),
    types: getUniqueValues(select("active"), "type"),
  }, {
    all: { count: 89, names: "9f87f05ef0d90b05ae489febcbb56d1c8a10fd332a68f09703915bd789163d91" },
    active: { count: 51, names: "aee5f9a89d24a5bd2f79c0ef858c941a6e1e40db7dd67724fe0d213b0e404ad4" },
    supplemental: { count: 29, names: "3625713a0e0d117b5b7d270ea044020b619686bbace222b859f222223e9f4e90" },
    deprecated: { count: 9, names: "b4d7c0ad079a28441e02647d8a8431617a5ab529d5fae82ee683811565bda269" },
    alias: ["minimalism-and-swiss-style"],
    missing: [],
    types: ["BI/Analytics", "General", "Mobile", "Platform/Material", "Platform/System"],
  });
});

test("release baseline rejects an unterminated catalog field", () => {
  assert.throws(() => parseStylesCSV('Status,Style ID\n"active,broken\n'), {
    message: "Unterminated quoted CSV field",
  });
});
