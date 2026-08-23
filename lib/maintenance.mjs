import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { s } from "./i18n.mjs";
import { ui } from "./prompt.mjs";
import { readJson, backupFile } from "./fs-utils.mjs";
import { computeDrift } from "./installer.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const BUNDLE_AGENTS = path.join(path.resolve(__dirname, ".."), "bundle", ".codex", "agents");

const CONFIG_TOP_KEYS = new Set(["model", "model_reasoning_effort"]);
const CONFIG_AGENTS_KEYS = new Set([
  "enabled",
  "max_concurrent_threads_per_session",
  "default_subagent_model",
  "default_subagent_reasoning_effort"
]);

export function buildStatus(target) {
  const settings = readJson(path.join(target, ".product-factory", "settings.json"));
  const skillMd = path.join(target, ".agents", "skills", "autonomous-product-factory", "SKILL.md");
  const installed = !!settings && fs.existsSync(skillMd);
  let skillVersion = null;
  if (fs.existsSync(skillMd)) {
    const m = fs.readFileSync(skillMd, "utf8").match(/Autonomous Product Factory v(\d+(?:\.\d+){0,2})/);
    skillVersion = m ? m[1] : null;
  }
  const agentsDir = path.join(target, ".codex", "agents");
  const agentCount = fs.existsSync(agentsDir)
    ? fs.readdirSync(agentsDir).filter((f) => f.endsWith(".toml")).length
    : 0;
  let drift = null;
  if (installed) {
    const d = computeDrift(target, settings);
    drift = {
      missing: d.missing.length,
      modified: d.modified.length,
      extra: d.extra.length,
      details: d
    };
  }
  return { ok: installed, installed, target, skillVersion, settings, agentCount, drift };
}

function stripManagedConfig(text) {
  const lines = text.replace(/\r\n/g, "\n").split("\n");
  const rows = [];
  let section = "";
  const keptKeys = {};
  let removedAny = false;
  for (const raw of lines) {
    const sm = raw.match(/^\s*\[([^\]]+)\]\s*(?:#.*)?$/);
    if (sm) {
      section = sm[1].trim();
      rows.push({ raw, kind: "header", section });
      continue;
    }
    const km = raw.match(/^\s*([A-Za-z_][\w-]*)\s*=/);
    const managed =
      km &&
      ((section === "" && CONFIG_TOP_KEYS.has(km[1])) ||
        (section === "agents" && CONFIG_AGENTS_KEYS.has(km[1])));
    if (managed) {
      rows.push({ raw, kind: "removed" });
      removedAny = true;
      continue;
    }
    if (km) (keptKeys[section] ||= []).push(km[1]);
    rows.push({ raw, kind: "keep", section });
  }
  if (!removedAny) return { text, changed: false };
  const finalRows = [];
  for (let i = 0; i < rows.length; i++) {
    const r = rows[i];
    if (r.kind === "header" && r.section === "agents") {
      let j = i + 1;
      let hasContent = false;
      while (j < rows.length && rows[j].kind !== "header") {
        if (rows[j].kind === "keep" && rows[j].raw.trim() !== "") hasContent = true;
        j++;
      }
      if (!hasContent) {
        i = j - 1;
        continue;
      }
    }
    if (r.kind !== "removed") finalRows.push(r.raw);
  }
  const cleaned = finalRows.join("\n").replace(/\n{3,}/g, "\n\n").trimEnd();
  return { text: cleaned.length ? cleaned + "\n" : "", changed: true };
}

function stripManagedBlock(text) {
  const begin = "<!-- APF_CODEX:BEGIN -->";
  const end = "<!-- APF_CODEX:END -->";
  const start = text.indexOf(begin);
  if (start < 0) return { text, removed: false };
  const finish = text.indexOf(end);
  if (finish < start) return { text, removed: false };
  const merged = (text.slice(0, start) + text.slice(finish + end.length)).replace(/^\s*\n+/, "").replace(/\n{3,}/g, "\n\n");
  return { text: merged, removed: true };
}

function rmIfEmptyDir(dir) {
  if (!fs.existsSync(dir)) return false;
  if (fs.readdirSync(dir).length > 0) return false;
  fs.rmdirSync(dir);
  return true;
}

export function uninstallTarget(target, opts = {}) {
  const lang = opts.lang || "en";
  const result = { removed: [], kept: [], backups: [] };
  const log = (label, p) => console.log(`  ${ui.green(s(lang, "removed"))}: ${p}`);

  const skillDir = path.join(target, ".agents", "skills", "autonomous-product-factory");
  if (fs.existsSync(skillDir)) {
    fs.rmSync(skillDir, { recursive: true, force: true });
    result.removed.push(".agents/skills/autonomous-product-factory/");
    log(s(lang, "removed"), ".agents/skills/autonomous-product-factory/");
  }

  const dstAgents = path.join(target, ".codex", "agents");
  if (fs.existsSync(dstAgents)) {
    const whitelist = new Set(
      fs.existsSync(BUNDLE_AGENTS)
        ? fs.readdirSync(BUNDLE_AGENTS).filter((f) => f.endsWith(".toml"))
        : []
    );
    let count = 0;
    for (const f of fs.readdirSync(dstAgents).filter((f) => whitelist.has(f))) {
      fs.rmSync(path.join(dstAgents, f));
      count++;
    }
    if (count) {
      result.removed.push(`.codex/agents/ (${count} managed agent files)`);
      console.log(`  ${ui.green(s(lang, "removed"))}: .codex/agents/ (${count})`);
    }
    rmIfEmptyDir(dstAgents);
    for (const f of fs.existsSync(dstAgents) ? fs.readdirSync(dstAgents) : []) {
      result.kept.push(`.codex/agents/${f}`);
    }
  }

  const configPath = path.join(target, ".codex", "config.toml");
  if (fs.existsSync(configPath)) {
    const original = fs.readFileSync(configPath, "utf8");
    const stripped = stripManagedConfig(original);
    if (stripped.changed) {
      const backup = backupFile(configPath);
      if (backup) result.backups.push(backup);
      if (stripped.text.trim()) fs.writeFileSync(configPath, stripped.text, "utf8");
      else fs.rmSync(configPath);
      result.removed.push(".codex/config.toml managed keys");
      console.log(`  ${ui.green(s(lang, "removed"))}: .codex/config.toml managed keys`);
    }
    if (stripped.text.trim() || !stripped.changed) result.kept.push(".codex/config.toml (unmanaged content)");
  }

  const agentsMd = path.join(target, "AGENTS.md");
  if (fs.existsSync(agentsMd)) {
    const original = fs.readFileSync(agentsMd, "utf8");
    const stripped = stripManagedBlock(original);
    if (stripped.removed) {
      const backup = backupFile(agentsMd);
      if (backup) result.backups.push(backup);
      if (stripped.text.trim()) fs.writeFileSync(agentsMd, stripped.text, "utf8");
      else fs.rmSync(agentsMd);
      result.removed.push("AGENTS.md managed block");
      console.log(`  ${ui.green(s(lang, "removed"))}: AGENTS.md managed block`);
    }
    if (stripped.text.trim()) result.kept.push("AGENTS.md (user content)");
  }

  const pfDir = path.join(target, ".product-factory");
  for (const name of ["settings.json", "LANGUAGE.md"]) {
    const p = path.join(pfDir, name);
    if (fs.existsSync(p)) {
      fs.rmSync(p);
      result.removed.push(`.product-factory/${name}`);
      log(s(lang, "removed"), `.product-factory/${name}`);
    }
  }
  rmIfEmptyDir(pfDir);
  if (fs.existsSync(pfDir)) result.kept.push(".product-factory/ (initiative data preserved)");

  if (opts.removeImpeccable) {
    for (const rel of [path.join(".agents", "skills", "impeccable"), ".impeccable"]) {
      const p = path.join(target, rel);
      if (fs.existsSync(p)) {
        fs.rmSync(p, { recursive: true, force: true });
        result.removed.push(rel.replaceAll("\\", "/") + "/");
        log(s(lang, "removed"), rel.replaceAll("\\", "/") + "/");
      }
    }
  }

  const hooks = path.join(target, ".codex", "hooks.json");
  if (fs.existsSync(hooks)) result.kept.push(".codex/hooks.json (created by Impeccable, review manually)");

  return result;
}
