import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { installFiles, computeDrift, doctor } from "../../lib/installer.mjs";
import { buildStatus, uninstallTarget } from "../../lib/maintenance.mjs";

function tmp() {
  return fs.mkdtempSync(path.join(os.tmpdir(), "apf-mnt-"));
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
    ...overrides
  };
}

test("computeDrift: fresh install has empty drift", () => {
  const t = tmp();
  installFiles(settings(t));
  const d = computeDrift(t, settings(t));
  assert.deepEqual(d, { missing: [], modified: [], extra: [] });
});

test("computeDrift: modified skill file is detected", () => {
  const t = tmp();
  installFiles(settings(t));
  const ref = path.join(t, ".agents", "skills", "autonomous-product-factory", "references", "gates.md");
  fs.writeFileSync(ref, fs.readFileSync(ref, "utf8") + "\nuser edit\n");
  const d = computeDrift(t, settings(t));
  assert.ok(d.modified.includes("skill/references/gates.md"), JSON.stringify(d));
});

test("computeDrift: deleted agent and extra skill file detected", () => {
  const t = tmp();
  installFiles(settings(t));
  fs.rmSync(path.join(t, ".codex", "agents", "qa-engineer.toml"));
  fs.writeFileSync(path.join(t, ".agents", "skills", "autonomous-product-factory", "notes.local.md"), "x");
  const d = computeDrift(t, settings(t));
  assert.ok(d.missing.includes("agents/qa-engineer.toml"));
  assert.ok(d.extra.includes("skill/notes.local.md"));
});

test("computeDrift: agent model tampering detected via re-patch comparison", () => {
  const t = tmp();
  installFiles(settings(t));
  const pmPath = path.join(t, ".codex", "agents", "product-manager.toml");
  fs.writeFileSync(pmPath, fs.readFileSync(pmPath, "utf8").replace('model = "gpt-5.6-sol"', 'model = "gpt-4o"'));
  const d = computeDrift(t, settings(t));
  assert.ok(d.modified.includes("agents/product-manager.toml"));
});

test("doctor: drift missing degrades to error, modified to warning", () => {
  const t = tmp();
  installFiles(settings(t));
  fs.rmSync(path.join(t, ".codex", "agents", "qa-engineer.toml"));
  const ref = path.join(t, ".agents", "skills", "autonomous-product-factory", "SKILL.md");
  fs.writeFileSync(ref, fs.readFileSync(ref, "utf8") + "\n<!-- user note -->\n");
  const d = doctor(t);
  assert.equal(d.ok, false);
  assert.ok(d.errors.some((e) => /drift missing.*qa-engineer/.test(e)));
  assert.ok(d.warnings.some((w) => /drift modified.*SKILL\.md/.test(w)));
});

test("buildStatus: not installed vs installed shapes", () => {
  const t = tmp();
  const before = buildStatus(t);
  assert.equal(before.ok, false);
  assert.equal(before.installed, false);

  installFiles(settings(t));
  const after = buildStatus(t);
  assert.equal(after.ok, true);
  assert.equal(after.skillVersion, "2.8");
  assert.equal(after.agentCount, 22);
  assert.deepEqual(
    { m: after.drift.missing, mo: after.drift.modified, e: after.drift.extra },
    { m: 0, mo: 0, e: 0 }
  );
  assert.deepEqual(after.drift.details, { missing: [], modified: [], extra: [] });
});

test("uninstallTarget: removes managed artifacts, preserves user content", () => {
  const t = tmp();
  installFiles(settings(t));

  const agentsMd = path.join(t, "AGENTS.md");
  fs.appendFileSync(agentsMd, "\n# My rules\ncustom-rule\n");
  const configPath = path.join(t, ".codex", "config.toml");
  fs.appendFileSync(configPath, "\nunmanaged_key = \"keep\"\n");

  const res = uninstallTarget(t, { lang: "en" });

  assert.ok(res.removed.some((r) => r.startsWith(".agents/skills/autonomous-product-factory")));
  assert.ok(res.removed.some((r) => /22 managed agent files/.test(r)));
  assert.ok(fs.existsSync(agentsMd), "AGENTS.md with user content must survive");
  const md = fs.readFileSync(agentsMd, "utf8");
  assert.ok(md.includes("custom-rule"));
  assert.ok(!md.includes("APF_CODEX"));

  const cfg = fs.readFileSync(configPath, "utf8");
  assert.ok(cfg.includes("keep"), "unmanaged config key must survive");
  assert.ok(!cfg.includes("default_subagent_model"));

  assert.ok(!fs.existsSync(path.join(t, ".agents", "skills", "autonomous-product-factory")));
  assert.ok(!fs.existsSync(path.join(t, ".product-factory")));
  assert.ok(res.backups.length >= 2, JSON.stringify(res.backups));
});

test("uninstallTarget: deletes AGENTS.md when only the managed block existed", () => {
  const t = tmp();
  installFiles(settings(t));
  uninstallTarget(t, { lang: "en" });
  assert.ok(!fs.existsSync(path.join(t, "AGENTS.md")));
  assert.ok(!fs.existsSync(path.join(t, ".codex", "config.toml")));
});

test("uninstallTarget: preserves initiative data in .product-factory", () => {
  const t = tmp();
  installFiles(settings(t));
  const initDir = path.join(t, ".product-factory", "initiatives", "APF-X");
  fs.mkdirSync(initDir, { recursive: true });
  fs.writeFileSync(path.join(initDir, "work-graph.json"), "{}");

  uninstallTarget(t, { lang: "en" });
  assert.ok(fs.existsSync(path.join(initDir, "work-graph.json")), "initiative data must survive");
});

test("uninstallTarget: --remove-impeccable gates impeccable dirs; hooks untouched", () => {
  const t = tmp();
  installFiles(settings(t));
  fs.mkdirSync(path.join(t, ".impeccable"), { recursive: true });
  fs.mkdirSync(path.join(t, ".agents", "skills", "impeccable"), { recursive: true });
  fs.writeFileSync(path.join(t, ".codex", "hooks.json"), "{}");

  let res = uninstallTarget(t, { lang: "en" });
  assert.ok(fs.existsSync(path.join(t, ".impeccable")));
  assert.ok(res.kept.includes(".codex/hooks.json (created by Impeccable, review manually)"));

  res = uninstallTarget(t, { lang: "en", removeImpeccable: true });
  assert.ok(!fs.existsSync(path.join(t, ".impeccable")));
  assert.ok(!fs.existsSync(path.join(t, ".agents", "skills", "impeccable")));
});

test("uninstallTarget: foreign toml files in .codex/agents are kept", () => {
  const t = tmp();
  installFiles(settings(t));
  fs.writeFileSync(path.join(t, ".codex", "agents", "my-own-agent.toml"), 'name = "mine"\n');
  const res = uninstallTarget(t, { lang: "en" });
  assert.ok(fs.existsSync(path.join(t, ".codex", "agents", "my-own-agent.toml")));
  assert.ok(res.kept.some((k) => k === ".codex/agents/my-own-agent.toml"));
});
