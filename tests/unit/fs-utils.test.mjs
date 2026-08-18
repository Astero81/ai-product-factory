import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { ensureDir, copyTree, backupFile, writeJson, readJson, replaceManagedBlock } from "../../lib/fs-utils.mjs";

function tmp() {
  return fs.mkdtempSync(path.join(os.tmpdir(), "apf-fs-"));
}

test("ensureDir creates nested directories", () => {
  const base = tmp();
  const p = path.join(base, "a", "b", "c");
  ensureDir(p);
  assert.ok(fs.existsSync(p));
  assert.ok(fs.statSync(p).isDirectory());
});

test("copyTree copies recursively with force", () => {
  const base = tmp();
  const src = path.join(base, "src");
  ensureDir(path.join(src, "sub"));
  fs.writeFileSync(path.join(src, "sub", "file.txt"), "hi");
  const dst = path.join(base, "dst");
  copyTree(src, dst);
  assert.equal(fs.readFileSync(path.join(dst, "sub", "file.txt"), "utf8"), "hi");
  fs.writeFileSync(path.join(src, "sub", "file.txt"), "changed");
  copyTree(src, dst);
  assert.equal(fs.readFileSync(path.join(dst, "sub", "file.txt"), "utf8"), "changed");
});

test("backupFile returns null when file missing", () => {
  const base = tmp();
  assert.equal(backupFile(path.join(base, "nope")), null);
});

test("backupFile copies file and returns path", () => {
  const base = tmp();
  const f = path.join(base, "config.toml");
  fs.writeFileSync(f, "data");
  const backup = backupFile(f);
  assert.ok(backup);
  assert.ok(backup.startsWith(f + ".apf-backup-"));
  assert.ok(fs.existsSync(backup));
  assert.equal(fs.readFileSync(backup, "utf8"), "data");
});

test("writeJson / readJson roundtrip", () => {
  const base = tmp();
  const f = path.join(base, "deep", "settings.json");
  writeJson(f, { a: 1, b: [2, 3] });
  assert.deepEqual(readJson(f), { a: 1, b: [2, 3] });
});

test("readJson returns fallback for missing or invalid file", () => {
  const base = tmp();
  assert.equal(readJson(path.join(base, "missing.json"), null), null);
  const bad = path.join(base, "bad.json");
  fs.writeFileSync(bad, "{not json");
  assert.equal(readJson(bad, "fb"), "fb");
});

test("replaceManagedBlock appends when no block exists", () => {
  const out = replaceManagedBlock("header\n", "<!-- B -->", "<!-- E -->", "BLOCK");
  assert.equal(out, "header\n\nBLOCK\n");
});

test("replaceManagedBlock replaces existing block, preserving surroundings", () => {
  const original = "before\n<!-- B -->\nOLD\n<!-- E -->\nafter\n";
  const out = replaceManagedBlock(original, "<!-- B -->", "<!-- E -->", "NEW");
  assert.equal(out, "before\nNEW\nafter\n");
  assert.ok(!out.includes("OLD"));
});

test("replaceManagedBlock keeps content after unclosed marker", () => {
  const original = "before\n<!-- B -->\nunclosed\n";
  const out = replaceManagedBlock(original, "<!-- B -->", "<!-- E -->", "BLOCK");
  assert.ok(out.includes("unclosed"));
  assert.ok(out.includes("BLOCK"));
});
