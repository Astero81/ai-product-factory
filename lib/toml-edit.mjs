function quote(value) {
  return JSON.stringify(String(value));
}

function sectionRanges(lines) {
  const sections = [];
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^\s*\[([^\]]+)\]\s*(?:#.*)?$/);
    if (m) sections.push({ name: m[1].trim(), start: i });
  }
  sections.forEach((s, i) => {
    s.end = i + 1 < sections.length ? sections[i + 1].start : lines.length;
  });
  return sections;
}

function upsertInRange(lines, start, end, key, renderedValue) {
  const re = new RegExp(`^\\s*${key.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\s*=`);
  for (let i = start; i < end; i++) {
    if (re.test(lines[i])) {
      lines[i] = `${key} = ${renderedValue}`;
      return;
    }
  }
  lines.splice(end, 0, `${key} = ${renderedValue}`);
}

export function patchCodexConfig(source, cfg) {
  let lines = source ? source.replace(/\r\n/g, "\n").split("\n") : [];
  if (lines.length === 1 && lines[0] === "") lines = [];

  let ranges = sectionRanges(lines);
  const firstSection = ranges.length ? ranges[0].start : lines.length;

  upsertInRange(lines, 0, firstSection, "model", quote(cfg.reasoningModel));
  // Recompute after insertion because indexes shifted.
  ranges = sectionRanges(lines);
  const firstSection2 = ranges.length ? ranges[0].start : lines.length;
  upsertInRange(lines, 0, firstSection2, "model_reasoning_effort", quote(cfg.reasoningEffort));

  ranges = sectionRanges(lines);
  let agents = ranges.find((s) => s.name === "agents");
  if (!agents) {
    if (lines.length && lines[lines.length - 1] !== "") lines.push("");
    lines.push("[agents]");
    agents = { name: "agents", start: lines.length - 1, end: lines.length };
  }

  const settings = [
    ["enabled", "true"],
    ["max_concurrent_threads_per_session", String(cfg.threads)],
    ["default_subagent_model", quote(cfg.workerModel)],
    ["default_subagent_reasoning_effort", quote(cfg.workerEffort)]
  ];

  for (const [key, value] of settings) {
    ranges = sectionRanges(lines);
    agents = ranges.find((s) => s.name === "agents");
    upsertInRange(lines, agents.start + 1, agents.end, key, value);
  }

  return lines.join("\n").replace(/\n{3,}/g, "\n\n").trimEnd() + "\n";
}

export function patchAgentToml(source, { model, effort, languageInstruction }) {
  let lines = source.replace(/\r\n/g, "\n").split("\n");

  function upsertTop(key, value) {
    const re = new RegExp(`^\\s*${key}\\s*=`);
    const idx = lines.findIndex((l) => re.test(l));
    if (idx >= 0) lines[idx] = `${key} = ${JSON.stringify(value)}`;
    else {
      const instructionIdx = lines.findIndex((l) => /^\s*developer_instructions\s*=/.test(l));
      lines.splice(instructionIdx >= 0 ? instructionIdx : lines.length, 0, `${key} = ${JSON.stringify(value)}`);
    }
  }

  upsertTop("model", model);
  upsertTop("model_reasoning_effort", effort);

  const marker = "[APF_LANGUAGE_POLICY]";
  const start = lines.findIndex((l) => l.includes('developer_instructions = """'));
  if (start >= 0) {
    // Remove previous managed language line(s).
    lines = lines.filter((l) => !l.includes(marker));
    const newStart = lines.findIndex((l) => l.includes('developer_instructions = """'));
    lines.splice(newStart + 1, 0, `${marker} ${languageInstruction}`);
  }
  return lines.join("\n");
}
