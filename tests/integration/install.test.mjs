import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

const BIN = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "..", "bin", "apf.mjs");

function tmp() {
  return fs.mkdtempSync(path.join(os.tmpdir(), "apf-e2e-"));
}

function cli(args) {
  return spawnSync(process.execPath, [BIN, ...args], { encoding: "utf8" });
}

const FLAGS = [
  "--reasoning-model=gpt-5.6-sol",
  "--worker-model=gpt-5.6-terra",
  "--reasoning-effort=high",
  "--worker-effort=medium",
  "--threads=8",
  "--skip-impeccable",
  "--yes"
];

test("install: English end-to-end via CLI", () => {
  const t = tmp();
  const r = cli(["install", `--target=${t}`, "--lang=en", ...FLAGS]);
  assert.equal(r.status, 0, r.stderr + r.stdout);
  assert.ok(fs.existsSync(path.join(t, ".codex", "config.toml")));
  assert.ok(fs.existsSync(path.join(t, "AGENTS.md")));
  const agentsDir = path.join(t, ".codex", "agents");
  assert.equal(fs.readdirSync(agentsDir).length, 22);
  const config = fs.readFileSync(path.join(t, ".codex", "config.toml"), "utf8");
  assert.match(config, /model = "gpt-5.6-sol"/);
  assert.match(config, /model_reasoning_effort = "high"/);
  assert.match(config, /default_subagent_model = "gpt-5.6-terra"/);
  assert.match(config, /default_subagent_reasoning_effort = "medium"/);
  assert.match(config, /max_concurrent_threads_per_session = 8/);
  const sel = fs.readFileSync(
    path.join(t, ".agents", "skills", "autonomous-product-factory", "references", "selected-language.md"),
    "utf8"
  );
  assert.match(sel, /English/);
  const settings = JSON.parse(fs.readFileSync(path.join(t, ".product-factory", "settings.json"), "utf8"));
  assert.equal(settings.language, "en");
  assert.equal(settings.reasoningEffort, "high");
});

test("install: Russian end-to-end via CLI", () => {
  const t = tmp();
  const r = cli(["install", `--target=${t}`, "--lang=ru", ...FLAGS]);
  assert.equal(r.status, 0, r.stderr + r.stdout);
  const sel = fs.readFileSync(
    path.join(t, ".agents", "skills", "autonomous-product-factory", "references", "selected-language.md"),
    "utf8"
  );
  assert.ok(/русск/i.test(sel));
  const pm = fs.readFileSync(path.join(t, ".codex", "agents", "product-manager.toml"), "utf8");
  assert.match(pm, /\[APF_LANGUAGE_POLICY\]/);
  assert.ok(/[\u0400-\u04FF]/.test(pm), "russian policy must contain Cyrillic");
  const settings = JSON.parse(fs.readFileSync(path.join(t, ".product-factory", "settings.json"), "utf8"));
  assert.equal(settings.language, "ru");
});

test("doctor: ok on fresh install, error on empty target", () => {
  const t = tmp();
  const install = cli(["install", `--target=${t}`, "--lang=en", ...FLAGS]);
  assert.equal(install.status, 0);
  const ok = cli(["doctor", `--target=${t}`]);
  assert.equal(ok.status, 0, ok.stdout + ok.stderr);
  assert.match(ok.stdout, /ok: true|OK|ok/);
  const empty = cli(["doctor", `--target=${tmp()}`]);
  assert.equal(empty.status, 1);
});

test("update: re-runs install preserving user AGENTS.md content", () => {
  const t = tmp();
  const install = cli(["install", `--target=${t}`, "--lang=en", ...FLAGS]);
  assert.equal(install.status, 0);
  const agentsMd = path.join(t, "AGENTS.md");
  fs.appendFileSync(agentsMd, "\n# User section\nmy-custom-rule\n");
  const update = cli(["update", `--target=${t}`]);
  assert.equal(update.status, 0, update.stdout + update.stderr);
  const content = fs.readFileSync(agentsMd, "utf8");
  assert.ok(content.includes("my-custom-rule"));
  assert.equal((content.match(/<!-- APF_CODEX:BEGIN -->/g) || []).length, 1);
  const doctor = cli(["doctor", `--target=${t}`]);
  assert.equal(doctor.status, 0);
});

test("configure: switches language and refreshes agents", () => {
  const t = tmp();
  const install = cli(["install", `--target=${t}`, "--lang=en", ...FLAGS]);
  assert.equal(install.status, 0);
  const configure = cli(["configure", `--target=${t}`, "--lang=ru", ...FLAGS]);
  assert.equal(configure.status, 0, configure.stdout + configure.stderr);
  const settings = JSON.parse(fs.readFileSync(path.join(t, ".product-factory", "settings.json"), "utf8"));
  assert.equal(settings.language, "ru");
  const pm = fs.readFileSync(path.join(t, ".codex", "agents", "product-manager.toml"), "utf8");
  assert.match(pm, /\[APF_LANGUAGE_POLICY\]/);
  assert.ok(/[\u0400-\u04FF]/.test(pm), "russian policy must contain Cyrillic");
});

test("reinstall: existing config.toml gets a backup and managed values stay pinned", () => {
  const t = tmp();
  const install = cli(["install", `--target=${t}`, "--lang=en", ...FLAGS]);
  assert.equal(install.status, 0);
  fs.writeFileSync(path.join(t, ".codex", "config.toml"), "model = \"user-model\"\napi_key = \"keep\"\n");
  const update = cli(["update", `--target=${t}`]);
  assert.equal(update.status, 0);
  const backups = fs.readdirSync(path.join(t, ".codex")).filter((f) => f.startsWith("config.toml.apf-backup-"));
  assert.equal(backups.length, 1);
  const config = fs.readFileSync(path.join(t, ".codex", "config.toml"), "utf8");
  assert.ok(config.includes("keep"), "unmanaged key must survive update");
  assert.match(config, /model = "gpt-5.6-sol"/);
  assert.ok(!config.includes("user-model"), "managed model must be re-pinned on update");
});

test("install: threads=0 falls back to default 8", () => {
  const t = tmp();
  const r = cli(["install", `--target=${t}`, "--lang=en", ...FLAGS, "--threads=0"]);
  assert.equal(r.status, 0, r.stderr + r.stdout);
  const config = fs.readFileSync(path.join(t, ".codex", "config.toml"), "utf8");
  assert.match(config, /max_concurrent_threads_per_session = 8/);
});
