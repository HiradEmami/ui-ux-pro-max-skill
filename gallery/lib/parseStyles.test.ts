import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import test from "node:test";

import { parseCssKeywords } from "./cssGenerator";
import { DEFAULT_FILTERS, filterStyles, getUniqueValues, withStatusFilter } from "./filterStyles";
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

function row(status: string, id: string, replacement = "", era = ""): string {
  const values: Record<string, string> = {
    Status: status, "Style Category": id, No: status === "active" ? "1" : "2",
    "Style ID": id, Aliases: `${id}-alias`, "Replacement Domain": replacement,
    "Replacement ID": replacement ? "Hero + CTA" : "", Type: "General",
    Keywords: "clean", "Primary Colors": "#ffffff", "Secondary Colors": "#000000",
    "CSS/Technical Keywords": "display: grid", Complexity: "Low", "Era/Origin": era,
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

test("changing status clears an unavailable era and retains an available era", () => {
  const styles = parseStylesCSV([
    headers.join(","),
    row("active", "swiss-style", "", "1950s Swiss"),
    row("active", "modern-active", "", "2020s Modern"),
    row("supplemental", "modern-candidate", "", "2020s Modern"),
  ].join("\n"));
  const filters = { ...DEFAULT_FILTERS, era: "1950s Swiss", search: "clean" };

  const supplemental = withStatusFilter(styles, filters, "supplemental");
  assert.deepEqual(supplemental, { ...filters, status: "supplemental", era: "" });
  assert.deepEqual(filterStyles(styles, supplemental).map((style) => style.styleId), [
    "modern-candidate",
  ]);

  const modern = { ...filters, era: "2020s Modern" };
  assert.deepEqual(withStatusFilter(styles, modern, "supplemental"), {
    ...modern,
    status: "supplemental",
  });
  assert.deepEqual(withStatusFilter(styles, filters, ""), { ...filters, status: "" });
});

test("changing status clears only unavailable type and complexity filters", () => {
  const styles = parseStylesCSV([
    headers.join(","),
    row("active", "liquid-glass"),
    row("supplemental", "mobile-style"),
    row("deprecated", "legacy-layout", "landing"),
  ].join("\n"));
  styles[0].type = "Platform/Material";
  styles[0].complexity = "High";
  styles[1].complexity = "High";

  const filters = {
    ...DEFAULT_FILTERS, search: "clean", type: "Platform/Material", complexity: "High",
  };
  const supplemental = withStatusFilter(styles, filters, "supplemental");
  assert.deepEqual(supplemental, { ...filters, status: "supplemental", type: "" });
  assert.deepEqual(filterStyles(styles, supplemental).map((s) => s.styleId), ["mobile-style"]);

  const general = { ...supplemental, type: "General" };
  const deprecated = withStatusFilter(styles, general, "deprecated");
  assert.deepEqual(deprecated, { ...general, status: "deprecated", complexity: "" });
  assert.deepEqual(filterStyles(styles, deprecated).map((s) => s.styleId), ["legacy-layout"]);
  assert.deepEqual(withStatusFilter(styles, filters, ""), { ...filters, status: "" });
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

test("CSS values keep the commas inside parentheses", () => {
  // adapted from Bento Box Grid, Glassmorphism and Bold Typography in data/styles.csv
  assert.deepEqual(
    parseCssKeywords(
      "display: grid, grid-template-columns: repeat(4, 1fr), gap: 16px, border-radius: 24px, box-shadow: 0 4px 6px rgba(0,0,0,0.05)",
    ),
    { display: "grid", gap: "16px", borderRadius: "24px", boxShadow: "0 4px 6px rgba(0,0,0,0.05)" },
  );
  assert.deepEqual(
    parseCssKeywords(
      "background: rgba(255, 255, 255, 0.15), border: 1px solid rgba(255,255,255,0.2), -webkit-backdrop-filter: blur(15px), z-index layering for depth",
    ),
    {
      background: "rgba(255, 255, 255, 0.15)",
      border: "1px solid rgba(255,255,255,0.2)",
      WebkitBackdropFilter: "blur(15px)",
    },
  );
  assert.deepEqual(parseCssKeywords("transition: 200ms cubic-bezier(0.25,0,0,1)"), {
    transition: "200ms cubic-bezier(0.25,0,0,1)",
  });
  assert.deepEqual(
    parseCssKeywords("background: linear-gradient(135deg, rgba(0,0,0,0.2), #FFFFFF), opacity: 0.9"),
    { background: "linear-gradient(135deg, rgba(0,0,0,0.2), #FFFFFF)", opacity: "0.9" },
  );
});

test("an unclosed parenthesis does not swallow the CSS pairs after it", () => {
  assert.deepEqual(parseCssKeywords("border: 1px solid rgba(0,0,0, gap: 8px"), {
    border: "1px solid rgba(0",
    gap: "8px",
  });
});
