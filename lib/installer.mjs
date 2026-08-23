import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";
import { s } from "./i18n.mjs";
import { askText, askConfirm, choose, ui } from "./prompt.mjs";
import { ensureDir, copyTree, backupFile, writeJson, readJson, replaceManagedBlock, hashFile, listTree } from "./fs-utils.mjs";
import { patchCodexConfig, patchAgentToml } from "./toml-edit.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PKG_ROOT = path.resolve(__dirname, "..");
const BUNDLE = path.join(PKG_ROOT, "bundle");
const MODELS = readJson(path.join(PKG_ROOT, "models.json"));
const ROLE_GROUPS = readJson(path.join(PKG_ROOT, "role-groups.json"));

const REASONING = new Set(ROLE_GROUPS.reasoning);
const WORKERS = new Set(ROLE_GROUPS.workers);

function languageInstruction(lang) {
  if (lang === "ru") {
    return "Все естественно-языковые ответы, отчёты, вопросы, рекомендации, документы и summary для parent/user должны быть на русском языке. Не переводить код, идентификаторы, команды, пути, API/library names и machine status IDs. Не смешивать русский и английский prose без необходимости.";
  }
  return "All natural-language responses, reports, questions, recommendations, documentation, and summaries for parent/user must be in English. Keep code, identifiers, commands, paths, API/library names, and machine status IDs in canonical form. Do not mix languages without a clear reason.";
}

function selectedLanguageMd(lang) {
  if (lang === "ru") return `# Selected Product Factory Language

Language: Russian
Locale: \`ru\`

Все пользовательские сообщения Product Factory, вопросы Adaptive Interview, варианты ответов, рекомендации, status/gate summaries и генерируемая документация должны быть на русском языке.

Все subagents должны возвращать естественно-языковые выводы и summary на русском языке.

Код, идентификаторы, пути, команды, API/library names и machine status IDs остаются в canonical form.

Для стандартных UI-фраз используй \`locale-ru.md\`.
`;
  return `# Selected Product Factory Language

Language: English
Locale: \`en\`

All user-facing Product Factory communication, Adaptive Interview questions, options, recommendations, status/gate summaries, and generated documentation must be in English.

All subagents must return natural-language findings and summaries in English.

Keep code, identifiers, paths, commands, API/library names, and machine status IDs in canonical form.

Use \`locale-en.md\` for standard framework UI phrases.
`;
}

function managedAgentsBlock(lang, settings) {
  const ru = lang === "ru";
  const body = ru ? `## Autonomous Product Factory — управляемые настройки

- Язык общения Product Factory: **русский**.
- Все пользовательские сообщения, опросы, рекомендации, отчёты и создаваемая продуктовая документация должны быть на русском.
- Все subagents должны возвращать естественно-языковые summary на русском.
- Код, команды, пути, API/library names и machine status IDs не переводить.
- Для substantial product/feature work используй \`autonomous-product-factory\`.
- Основная модель рассуждений: \`${settings.reasoningModel}\`, effort: \`${settings.reasoningEffort}\`.
- Worker-модель: \`${settings.workerModel}\`, effort: \`${settings.workerEffort}\`.
- Не начинать implementation до Planning Gate PASS.
- \`SUBMITTED != DONE\`.
- Не ждать long-running dev server в foreground; использовать Runtime Service Manager.
` : `## Autonomous Product Factory — managed settings

- Product Factory communication language: **English**.
- All user-facing communication, interviews, recommendations, reports, and generated product documentation must be in English.
- All subagents must return natural-language summaries in English.
- Keep code, commands, paths, API/library names, and machine status IDs untranslated.
- For substantial product/feature work use \`autonomous-product-factory\`.
- Reasoning model: \`${settings.reasoningModel}\`, effort: \`${settings.reasoningEffort}\`.
- Worker model: \`${settings.workerModel}\`, effort: \`${settings.workerEffort}\`.
- Do not start implementation before Planning Gate PASS.
- \`SUBMITTED != DONE\`.
- Never wait on long-running dev servers in foreground; use Runtime Service Manager.
`;
  return `<!-- APF_CODEX:BEGIN -->\n${body}\n<!-- APF_CODEX:END -->`;
}

export function parseArgs(argv) {
  const out = { command: "install" };
  const positional = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith("--")) { positional.push(a); continue; }
    const [key, inline] = a.slice(2).split("=", 2);
    const value = inline ?? (argv[i + 1] && !argv[i + 1].startsWith("--") ? argv[++i] : true);
    out[key.replace(/-/g, "_")] = value;
  }
  if (positional[0]) out.command = positional[0];
  return out;
}

function invalidChoice(lang, min, max) {
  return s(lang, "invalidChoice").replace("{min}", String(min)).replace("{max}", String(max));
}

function modelItems(lang, reasoning) {
  const rec = MODELS.recommended.map((m) => ({
    value: m.id,
    label: lang === "ru" ? m.label_ru : m.label_en
  }));
  rec.push({ value: "__custom__", label: s(lang, "customModel") });
  return rec;
}

async function chooseModel(lang, messageKey, defaultId, reasoning) {
  const items = modelItems(lang, reasoning);
  const defaultIndex = Math.max(0, items.findIndex((x) => x.value === defaultId));
  const chosen = await choose(s(lang, messageKey), items, defaultIndex, invalidChoice(lang, 1, items.length));
  if (chosen !== "__custom__") return chosen;
  return await askText(s(lang, "customModelAsk"));
}

async function chooseEffort(lang, messageKey, def) {
  const opts = ["minimal", "low", "medium", "high", "xhigh"].map((v) => ({ value: v, label: v }));
  return choose(s(lang, messageKey), opts, opts.findIndex((x) => x.value === def), invalidChoice(lang, 1, opts.length));
}

export async function collectInteractive(args = {}) {
  if (args.from) {
    const fromPath = args.from === "saved"
      ? path.resolve(String(args.target || process.cwd()), ".product-factory", "settings.json")
      : path.resolve(String(args.from));
    const saved = readJson(fromPath);
    if (!saved) throw new Error(s(args.lang || saved?.language || "en", "fromMissing"));
    args.lang = args.lang || saved.language;
    args.target = args.target || saved.target;
    args.reasoning_model = args.reasoning_model || saved.reasoningModel;
    args.reasoning_effort = args.reasoning_effort || saved.reasoningEffort;
    args.worker_model = args.worker_model || saved.workerModel;
    args.worker_effort = args.worker_effort || saved.workerEffort;
    args.threads = args.threads || saved.threads;
    if (args.skip_impeccable === undefined && args.impeccable === undefined) args.impeccable = saved.impeccable;
    args.yes = true;
  }

  let lang = args.lang;
  if (!["ru", "en"].includes(lang)) {
    lang = await choose(s("en", "languagePrompt"), [
      { value: "ru", label: "Русский" },
      { value: "en", label: "English" }
    ], 0, "Введите 1 или 2 / Enter 1 or 2");
  }

  console.log(`\n${ui.bold(ui.cyan(s(lang, "title")))}\n`);

  let target = args.target ? path.resolve(String(args.target)) : path.resolve(await askText(s(lang, "target"), process.cwd()));
  if (!fs.existsSync(target)) {
    if (!(await askConfirm(s(lang, "targetMissing"), true))) throw new Error("CANCELLED");
    fs.mkdirSync(target, { recursive: true });
  }

  const reasoningModel = args.reasoning_model || await chooseModel(lang, "chooseReasoning", "gpt-5.6-sol", true);
  const reasoningEffort = args.reasoning_effort || await chooseEffort(lang, "chooseEffortReasoning", "high");
  const workerModel = args.worker_model || await chooseModel(lang, "chooseWorker", "gpt-5.6-terra", false);
  const workerEffort = args.worker_effort || await chooseEffort(lang, "chooseEffortWorker", "medium");
  const threads = Number(args.threads || await askText(s(lang, "concurrency"), "8"));
  const impeccable = args.skip_impeccable ? false :
    (args.impeccable === "false" || args.impeccable === false) ? false :
    (args.impeccable === true || args.impeccable === "true") ? true :
    await askConfirm(s(lang, "installImpeccable"), true);

  const settings = {
    installerVersion: "2.8.0",
    skillVersion: "2.8",
    installedAt: new Date().toISOString(),
    language: lang,
    target,
    reasoningModel,
    reasoningEffort,
    workerModel,
    workerEffort,
    threads: Number.isFinite(threads) && threads > 0 ? Math.floor(threads) : 8,
    impeccable
  };

  console.log(`\n${ui.bold(s(lang, "summary"))}`);
  console.log(`  ${s(lang, "language")}: ${lang === "ru" ? "Русский" : "English"}`);
  console.log(`  ${s(lang, "reasoningModel")}: ${reasoningModel}`);
  console.log(`  ${s(lang, "reasoningEffort")}: ${reasoningEffort}`);
  console.log(`  ${s(lang, "workerModel")}: ${workerModel}`);
  console.log(`  ${s(lang, "workerEffort")}: ${workerEffort}`);
  console.log(`  ${s(lang, "threads")}: ${settings.threads}`);
  console.log(`  ${s(lang, "impeccableLabel")}: ${impeccable ? s(lang, "yes") : s(lang, "no")}`);
  console.log(`  ${s(lang, "target")}: ${target}\n`);

  if (!args.yes && !(await askConfirm(s(lang, "confirm"), true))) throw new Error("CANCELLED");
  return settings;
}

export function installFiles(settings, { refresh = true } = {}) {
  const lang = settings.language;
  const target = settings.target;
  console.log(ui.cyan(s(lang, "copying")));

  const srcSkill = path.join(BUNDLE, ".agents", "skills", "autonomous-product-factory");
  const dstSkill = path.join(target, ".agents", "skills", "autonomous-product-factory");
  if (refresh && fs.existsSync(dstSkill)) fs.rmSync(dstSkill, { recursive: true, force: true });
  copyTree(srcSkill, dstSkill);

  const srcAgents = path.join(BUNDLE, ".codex", "agents");
  const dstAgents = path.join(target, ".codex", "agents");
  ensureDir(dstAgents);
  for (const file of fs.readdirSync(srcAgents).filter((f) => f.endsWith(".toml"))) {
    fs.copyFileSync(path.join(srcAgents, file), path.join(dstAgents, file));
  }

  console.log(ui.cyan(s(lang, "locale")));
  fs.writeFileSync(
    path.join(dstSkill, "references", "selected-language.md"),
    selectedLanguageMd(lang),
    "utf8"
  );

  console.log(ui.cyan(s(lang, "agents")));
  for (const file of fs.readdirSync(dstAgents).filter((f) => f.endsWith(".toml"))) {
    const stem = file.replace(/\.toml$/, "");
    const isReasoning = REASONING.has(stem);
    const isWorker = WORKERS.has(stem);
    const model = isReasoning ? settings.reasoningModel : settings.workerModel;
    const effort = isReasoning ? settings.reasoningEffort : settings.workerEffort;
    // Unknown APF agent roles default to worker model.
    const source = fs.readFileSync(path.join(dstAgents, file), "utf8");
    const patched = patchAgentToml(source, {
      model: isReasoning || isWorker ? model : settings.workerModel,
      effort: isReasoning || isWorker ? effort : settings.workerEffort,
      languageInstruction: languageInstruction(lang)
    });
    fs.writeFileSync(path.join(dstAgents, file), patched, "utf8");
  }

  console.log(ui.cyan(s(lang, "config")));
  const configPath = path.join(target, ".codex", "config.toml");
  ensureDir(path.dirname(configPath));
  const originalConfig = fs.existsSync(configPath) ? fs.readFileSync(configPath, "utf8") : "";
  if (originalConfig) {
    const backup = backupFile(configPath);
    if (backup) console.log(`  ${s(lang, "backup")}: ${backup}`);
  }
  fs.writeFileSync(configPath, patchCodexConfig(originalConfig, settings), "utf8");

  const agentsMd = path.join(target, "AGENTS.md");
  const originalAgents = fs.existsSync(agentsMd) ? fs.readFileSync(agentsMd, "utf8") : "";
  const block = managedAgentsBlock(lang, settings);
  const mergedAgents = replaceManagedBlock(originalAgents, "<!-- APF_CODEX:BEGIN -->", "<!-- APF_CODEX:END -->", block);
  fs.writeFileSync(agentsMd, mergedAgents.trimStart(), "utf8");

  const pfDir = path.join(target, ".product-factory");
  ensureDir(pfDir);
  writeJson(path.join(pfDir, "settings.json"), settings);
  fs.writeFileSync(path.join(pfDir, "LANGUAGE.md"), selectedLanguageMd(lang), "utf8");
}

export function installImpeccable(settings) {
  if (!settings.impeccable) return { skipped: true };
  const lang = settings.language;
  console.log(ui.cyan(s(lang, "impeccable")));
  const isWin = process.platform === "win32";
  const npm = isWin ? "npm.cmd" : "npm";
  const skillPath = path.join(settings.target, ".agents", "skills", "impeccable", "SKILL.md");
  const action = fs.existsSync(skillPath) ? "update" : "install";
  const args = [
    "exec", "--yes",
    "--registry", "https://registry.npmjs.org/",
    "--package=impeccable@latest",
    "--", "impeccable", action,
    "--providers=codex",
    "--scope=project"
  ];
  const spawnOpts = { cwd: settings.target, stdio: "inherit" };
  const runNpm = (argv) => isWin
    ? spawnSync([npm, ...argv].join(" "), { ...spawnOpts, shell: true })
    : spawnSync(npm, argv, { ...spawnOpts, shell: false });
  let r = runNpm(args);
  if (r.status !== 0 && action === "update") {
    const retry = [...args];
    const idx = retry.indexOf("update");
    retry[idx] = "install";
    r = runNpm(retry);
  }
  if (r.status !== 0) {
    throw new Error(lang === "ru" ? "Не удалось установить/обновить Impeccable." : "Failed to install/update Impeccable.");
  }
  return { skipped: false, installed: true };
}

function extractTomlValue(text, key) {
  const re = new RegExp(`^\\s*${key}\\s*=\\s*"([^"]+)"`, "m");
  return text.match(re)?.[1] ?? null;
}

export function computeDrift(target, settings) {
  const lang = settings.language || settings.lang || "en";
  const missing = [];
  const modified = [];
  const extra = [];

  const srcSkill = path.join(BUNDLE, ".agents", "skills", "autonomous-product-factory");
  const dstSkill = path.join(target, ".agents", "skills", "autonomous-product-factory");
  const bundleRel = new Set(listTree(srcSkill));
  for (const rel of bundleRel) {
    const dst = path.join(dstSkill, ...rel.split("/"));
    if (!fs.existsSync(dst)) {
      missing.push(`skill/${rel}`);
      continue;
    }
    let same;
    if (rel === "references/selected-language.md") {
      same = fs.readFileSync(dst, "utf8") === selectedLanguageMd(lang);
    } else {
      same = hashFile(path.join(srcSkill, ...rel.split("/"))) === hashFile(dst);
    }
    if (!same) modified.push(`skill/${rel}`);
  }
  if (fs.existsSync(dstSkill)) {
    const installedRel = new Set(listTree(dstSkill));
    for (const rel of installedRel) {
      if (!bundleRel.has(rel)) extra.push(`skill/${rel}`);
    }
  }

  const srcAgents = path.join(BUNDLE, ".codex", "agents");
  const dstAgents = path.join(target, ".codex", "agents");
  for (const file of fs.readdirSync(srcAgents).filter((f) => f.endsWith(".toml"))) {
    const dstA = path.join(dstAgents, file);
    if (!fs.existsSync(dstA)) {
      missing.push(`agents/${file}`);
      continue;
    }
    const stem = file.replace(/\.toml$/, "");
    const isReasoning = REASONING.has(stem);
    const isWorker = WORKERS.has(stem);
    const model = isReasoning ? settings.reasoningModel : settings.workerModel;
    const effort = isReasoning ? settings.reasoningEffort : settings.workerEffort;
    const expected = patchAgentToml(fs.readFileSync(path.join(srcAgents, file), "utf8"), {
      model: isReasoning || isWorker ? model : settings.workerModel,
      effort: isReasoning || isWorker ? effort : settings.workerEffort,
      languageInstruction: languageInstruction(lang)
    });
    if (fs.readFileSync(dstA, "utf8") !== expected) modified.push(`agents/${file}`);
  }

  return { missing, modified, extra };
}

export function doctor(target, lang = "en") {
  const errors = [];
  const warnings = [];
  const settingsPath = path.join(target, ".product-factory", "settings.json");
  const settings = readJson(settingsPath);
  if (!settings) errors.push(".product-factory/settings.json missing");

  const skillFile = path.join(target, ".agents", "skills", "autonomous-product-factory", "SKILL.md");
  if (!fs.existsSync(skillFile)) errors.push("Product Factory SKILL.md missing");

  const selectedLang = path.join(target, ".agents", "skills", "autonomous-product-factory", "references", "selected-language.md");
  if (!fs.existsSync(selectedLang)) errors.push("selected-language.md missing");

  const configPath = path.join(target, ".codex", "config.toml");
  if (!fs.existsSync(configPath)) errors.push(".codex/config.toml missing");
  else if (settings) {
    const cfg = fs.readFileSync(configPath, "utf8");
    if (extractTomlValue(cfg, "model") !== settings.reasoningModel) warnings.push("Top-level Codex model differs from saved reasoning model.");
  }

  const agentDir = path.join(target, ".codex", "agents");
  if (!fs.existsSync(agentDir)) errors.push(".codex/agents missing");
  else if (settings) {
    const present = new Set(fs.readdirSync(agentDir).filter((f) => f.endsWith(".toml")).map((f) => f.replace(/\.toml$/, "")));
    for (const stem of REASONING) {
      if (!present.has(stem)) errors.push(`${stem}.toml missing`);
    }
    for (const stem of WORKERS) {
      if (!present.has(stem)) errors.push(`${stem}.toml missing`);
    }
    for (const file of fs.readdirSync(agentDir).filter((f) => f.endsWith(".toml"))) {
      const stem = file.replace(/\.toml$/, "");
      if (!REASONING.has(stem) && !WORKERS.has(stem)) continue;
      const txt = fs.readFileSync(path.join(agentDir, file), "utf8");
      const actual = extractTomlValue(txt, "model");
      const expected = REASONING.has(stem) ? settings.reasoningModel : settings.workerModel;
      if (actual !== expected) warnings.push(`${file}: model=${actual}, expected=${expected}`);
      if (!txt.includes("[APF_LANGUAGE_POLICY]")) warnings.push(`${file}: language policy missing`);
    }
  }

  const result = { ok: errors.length === 0, errors, warnings, settings };
  if (settings && fs.existsSync(skillFile)) {
    result.drift = computeDrift(target, settings);
    for (const m of result.drift.missing) errors.push(`drift missing: ${m}`);
    for (const m of result.drift.modified) warnings.push(`drift modified (user customization?): ${m}`);
    for (const m of result.drift.extra) warnings.push(`drift extra file: ${m}`);
    result.ok = errors.length === 0;
  }
  return result;
}

export async function run(argv) {
  const args = parseArgs(argv);
  const command = args.command;

  if (command === "doctor") {
    const target = path.resolve(String(args.target || process.cwd()));
    const saved = readJson(path.join(target, ".product-factory", "settings.json"));
    const lang = args.lang || saved?.language || "en";
    const result = doctor(target, lang);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ok) process.exitCode = 1;
    return;
  }

  if (command === "status") {
    const { buildStatus } = await import("./maintenance.mjs");
    const target = path.resolve(String(args.target || process.cwd()));
    const st = buildStatus(target);
    console.log(JSON.stringify(st, null, 2));
    if (!st.ok) process.exitCode = 1;
    return;
  }

  if (command === "uninstall") {
    const { uninstallTarget } = await import("./maintenance.mjs");
    const target = path.resolve(String(args.target || process.cwd()));
    const saved = readJson(path.join(target, ".product-factory", "settings.json"));
    const lang = args.lang || saved?.language || "en";
    const installedHere =
      fs.existsSync(path.join(target, ".agents", "skills", "autonomous-product-factory")) ||
      fs.existsSync(path.join(target, ".product-factory", "settings.json"));
    if (!installedHere) {
      console.log(ui.yellow(s(lang, "uninstallNothing")));
      return;
    }
    if (!args.yes && !(await askConfirm(s(lang, "uninstallConfirm"), false))) {
      console.log(s(lang, "cancelled"));
      return;
    }
    console.log(ui.bold(s(lang, "uninstallTitle")));
    uninstallTarget(target, { lang, removeImpeccable: !!args.remove_impeccable });
    console.log(ui.green(s(lang, "done")));
    return;
  }

  if (command === "update") {
    const target = path.resolve(String(args.target || process.cwd()));
    const saved = readJson(path.join(target, ".product-factory", "settings.json"));
    if (!saved) {
      console.error(ui.red(s(args.lang || "en", "noSettings")));
      process.exitCode = 2;
      return;
    }
    saved.target = target;
    saved.installedAt = new Date().toISOString();
    console.log(ui.bold(s(saved.language, "updateTitle")));
    installFiles(saved, { refresh: true });
    if (!args.skip_impeccable) installImpeccable(saved);
    const result = doctor(target, saved.language);
    if (!result.ok) throw new Error(JSON.stringify(result.errors));
    console.log(ui.green(s(saved.language, "done")));
    console.log(ui.yellow(s(saved.language, "hooksNote")));
    return;
  }

  // configure re-runs wizard and refreshes files/models/language.
  const settings = await collectInteractive(args);
  console.log(ui.cyan(s(settings.language, command === "configure" ? "configureTitle" : "installing")));
  installFiles(settings, { refresh: true });
  if (!args.skip_impeccable) installImpeccable(settings);
  console.log(ui.cyan(s(settings.language, "doctor")));
  const result = doctor(settings.target, settings.language);
  if (!result.ok) throw new Error(JSON.stringify(result.errors));
  console.log(ui.green(s(settings.language, "doctorOk")));
  console.log(ui.green(s(settings.language, "done")));
  console.log(ui.yellow(s(settings.language, "hooksNote")));
  console.log(ui.dim(s(settings.language, "builtinUiNote")));
}
