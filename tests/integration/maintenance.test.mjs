import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

const BIN = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "..", "bin", "apf.mjs");

function tmp() {
  return fs.mkdtempSync(path.join(os.tmpdir(), "apf-mnt-e2e-"));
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

test("e2e: status -> drift warning -> uninstall -> status exit 1", () => {
  const t = tmp();
  const install = cli(["install", `--target=${t}`, "--lang=en", ...FLAGS]);
  assert.equal(install.status, 0, install.stderr);

  const st1 = JSON.parse(cli(["status", `--target=${t}`]).stdout);
  assert.equal(st1.ok, true);
  assert.equal(st1.skillVersion, "2.8");
  assert.equal(st1.drift.missing, 0);

  const skillFile = path.join(t, ".agents", "skills", "autonomous-product-factory", "references", "gates.md");
  fs.writeFileSync(skillFile, fs.readFileSync(skillFile, "utf8") + "\n<!-- local tweak -->\n");
  const doc = cli(["doctor", `--target=${t}`]);
  assert.equal(doc.status, 0, "modified files are warnings, not errors");
  assert.match(doc.stdout, /drift modified.*gates\.md/);

  const un = cli(["uninstall", `--target=${t}`, "--lang=en", "--yes"]);
  assert.equal(un.status, 0, un.stdout + un.stderr);
  assert.ok(!fs.existsSync(path.join(t, ".agents", "skills", "autonomous-product-factory")));

  const st2 = cli(["status", `--target=${t}`]);
  assert.equal(st2.status, 1);
  assert.equal(JSON.parse(st2.stdout).installed, false);
});

test("e2e: uninstall is idempotent and reports nothing to do", () => {
  const t = tmp();
  cli(["uninstall", `--target=${t}`, "--yes"]);
  const r = cli(["uninstall", `--target=${t}`, "--yes"]);
  assert.equal(r.status, 0);
  assert.match(r.stdout, /Nothing to do|нечего/i);
});

test("e2e: uninstall --remove-impeccable removes impeccable artifacts", () => {
  const t = tmp();
  cli(["install", `--target=${t}`, "--lang=en", ...FLAGS]);
  fs.mkdirSync(path.join(t, ".impeccable"), { recursive: true });
  fs.writeFileSync(path.join(t, ".impeccable", "config.local.json"), "{}");
  const r = cli(["uninstall", `--target=${t}`, "--yes", "--remove-impeccable"]);
  assert.equal(r.status, 0, r.stdout + r.stderr);
  assert.ok(!fs.existsSync(path.join(t, ".impeccable")));
});

test("e2e: install --from saved settings runs headlessly with overrides", () => {
  const t1 = tmp();
  const t2 = tmp();
  const first = cli(["install", `--target=${t1}`, "--lang=ru", ...FLAGS]);
  assert.equal(first.status, 0, first.stderr);

  const second = cli([
    "install",
    `--target=${t2}`,
    "--from=saved",
    `--reasoning-effort=low`
  ].map((a) => a.replace("--from=saved", `--from=${path.join(t1, ".product-factory", "settings.json")}`)));
  assert.equal(second.status, 0, second.stdout + second.stderr);

  const st = JSON.parse(cli(["status", `--target=${t2}`]).stdout);
  assert.equal(st.ok, true);
  assert.equal(st.settings.language, "ru");
  assert.equal(st.settings.reasoningEffort, "low");
  assert.equal(st.settings.reasoningModel, "gpt-5.6-sol");

  const sel = fs.readFileSync(
    path.join(t2, ".agents", "skills", "autonomous-product-factory", "references", "selected-language.md"),
    "utf8"
  );
  assert.ok(/русск/i.test(sel));
});

test("e2e: install --from missing file fails with clear message", () => {
  const r = cli(["install", `--target=${tmp()}`, "--from=Z:/definitely/missing/settings.json"]);
  assert.notEqual(r.status, 0);
  assert.match(r.stderr + r.stdout, /--from/);
});
