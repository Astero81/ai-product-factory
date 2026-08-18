import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { parseArgs, installFiles, installImpeccable, doctor } from "../../lib/installer.mjs";

function tmp() {
  return fs.mkdtempSync(path.join(os.tmpdir(), "apf-inst-"));
}

function settings(target, overrides = {}) {
  return {
    target,
    lang: "en",
    language: "en",
    reasoningModel: "gpt-5.6-sol",
    reasoningEffort: "high",
    workerModel: "gpt-5.6-terra",
    workerEffort: "medium",
    threads: 8,
    impeccable: false,
    force: false,
    update: false,
    ...overrides
  };
}

test("parseArgs: positional command and flags", () => {
  const a = parseArgs(["install", "--target=dir", "--lang", "ru", "--yes"]);
  assert.equal(a.command, "install");
  assert.equal(a.target, "dir");
  assert.equal(a.lang, "ru");
  assert.equal(a.yes, true);
});

test("parseArgs: kebab-case keys are normalized to underscores", () => {
  const a = parseArgs(["install", "--reasoning-model", "x", "--worker-effort=y"]);
  assert.equal(a.reasoning_model, "x");
  assert.equal(a.worker_effort, "y");
});

test("parseArgs: no value means true", () => {
  const a = parseArgs(["doctor", "--skip-impeccable"]);
  assert.equal(a.skip_impeccable, true);
  assert.equal(a.command, "doctor");
});

test("parseArgs: unknown flags kept", () => {
  const a = parseArgs(["install", "--whatever=1"]);
  assert.equal(a.whatever, "1");
});

test("installFiles: writes full tree and settings.json", () => {
  const t = tmp();
  const s = settings(t);
  installFiles(s);
  assert.ok(fs.existsSync(path.join(t, ".codex", "config.toml")));
  assert.ok(fs.existsSync(path.join(t, "AGENTS.md")));
  assert.ok(fs.existsSync(path.join(t, ".agents", "skills", "autonomous-product-factory", "SKILL.md")));
  assert.ok(fs.existsSync(path.join(t, ".agents", "skills", "autonomous-product-factory", "references", "selected-language.md")));
  assert.ok(fs.existsSync(path.join(t, ".product-factory", "LANGUAGE.md")));
  const settingsJson = JSON.parse(fs.readFileSync(path.join(t, ".product-factory", "settings.json"), "utf8"));
  assert.equal(settingsJson.language, "en");
  assert.equal(settingsJson.reasoningModel, "gpt-5.6-sol");
  assert.equal(settingsJson.threads, 8);
  assert.ok(fs.existsSync(path.join(t, ".codex", "agents", "product-manager.toml")));
  assert.ok(fs.existsSync(path.join(t, ".codex", "agents", "frontend-engineer.toml")));
});

test("installFiles: refresh replaces managed block but keeps user content", () => {
  const t = tmp();
  const s = settings(t);
  installFiles(s);
  const agentsMd = path.join(t, "AGENTS.md");
  fs.appendFileSync(agentsMd, "\n# My custom rules\nkeep-me\n");
  installFiles(s);
  const content = fs.readFileSync(agentsMd, "utf8");
  assert.ok(content.includes("# My custom rules"));
  assert.ok(content.includes("keep-me"));
  const blockCount = (content.match(/<!-- APF_CODEX:BEGIN -->/g) || []).length;
  assert.equal(blockCount, 1);
});

test("installFiles: refresh pins managed config values and backs up old config", () => {
  const t = tmp();
  const s = settings(t);
  installFiles(s);
  fs.writeFileSync(path.join(t, ".codex", "config.toml"), "model = \"custom\"\napi_key = \"keep\"\n");
  installFiles(s);
  const config = fs.readFileSync(path.join(t, ".codex", "config.toml"), "utf8");
  assert.ok(config.includes("keep"), "unmanaged key must survive refresh");
  assert.ok(!config.includes("custom"), "managed model value must be re-pinned");
  assert.match(config, /model = "gpt-5.6-sol"/);
  const backups = fs.readdirSync(path.join(t, ".codex")).filter((f) => f.startsWith("config.toml.apf-backup-"));
  assert.equal(backups.length, 1);
});

test("installFiles: reasoning and worker roles get correct models", () => {
  const t = tmp();
  installFiles(settings(t));
  const pm = fs.readFileSync(path.join(t, ".codex", "agents", "product-manager.toml"), "utf8");
  assert.match(pm, /model = "gpt-5.6-sol"/);
  assert.match(pm, /model_reasoning_effort = "high"/);
  const fe = fs.readFileSync(path.join(t, ".codex", "agents", "frontend-engineer.toml"), "utf8");
  assert.match(fe, /model = "gpt-5.6-terra"/);
  assert.match(fe, /model_reasoning_effort = "medium"/);
  // every agent file gets the language policy marker
  const agentsDir = path.join(t, ".codex", "agents");
  for (const f of fs.readdirSync(agentsDir)) {
    const content = fs.readFileSync(path.join(agentsDir, f), "utf8");
    assert.ok(content.includes("[APF_LANGUAGE_POLICY]"), `${f} missing language policy`);
  }
});

test("installFiles: Russian install writes Russian language files", () => {
  const t = tmp();
  installFiles(settings(t, { lang: "ru", language: "ru" }));
  const sel = fs.readFileSync(
    path.join(t, ".agents", "skills", "autonomous-product-factory", "references", "selected-language.md"),
    "utf8"
  );
  assert.ok(/русск|Russian/i.test(sel));
  const pm = fs.readFileSync(path.join(t, ".codex", "agents", "product-manager.toml"), "utf8");
  assert.match(pm, /\[APF_LANGUAGE_POLICY\]/);
  assert.ok(/[\u0400-\u04FF]/.test(pm), "russian policy must contain Cyrillic");
  const settingsJson = JSON.parse(fs.readFileSync(path.join(t, ".product-factory", "settings.json"), "utf8"));
  assert.equal(settingsJson.language, "ru");
});

test("installImpeccable: skipped when impeccable disabled", () => {
  const t = tmp();
  const s = settings(t, { impeccable: false });
  const result = installImpeccable(s);
  assert.equal(result.skipped, true);
  assert.ok(!fs.existsSync(path.join(t, ".impeccable", "package.json")));
});

test("doctor: reports not-installed target", () => {
  const t = tmp();
  const d = doctor(t);
  assert.equal(d.ok, false);
  assert.ok(d.errors.length > 0);
});

test("doctor: full install passes, wrong model is only a warning", () => {
  const t = tmp();
  const s = settings(t);
  installFiles(s);
  const d = doctor(t);
  assert.equal(d.ok, true, JSON.stringify(d.errors));
  assert.equal(d.warnings.length, 0);

  // tamper with the model: must degrade to a warning, not an error
  const pmPath = path.join(t, ".codex", "agents", "product-manager.toml");
  const pm = fs.readFileSync(pmPath, "utf8").replace('model = "gpt-5.6-sol"', 'model = "gpt-4o"');
  fs.writeFileSync(pmPath, pm);
  const d2 = doctor(t);
  assert.equal(d2.ok, true);
  assert.ok(d2.warnings.some((w) => /product-manager/.test(w)));
});

test("doctor: missing agent file is an error", () => {
  const t = tmp();
  installFiles(settings(t));
  fs.rmSync(path.join(t, ".codex", "agents", "frontend-engineer.toml"));
  const d = doctor(t);
  assert.equal(d.ok, false);
  assert.ok(d.errors.some((e) => /frontend-engineer/.test(e)));
});
