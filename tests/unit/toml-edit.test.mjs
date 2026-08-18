import { test } from "node:test";
import assert from "node:assert/strict";
import { patchCodexConfig, patchAgentToml } from "../../lib/toml-edit.mjs";

const CFG = {
  reasoningModel: "gpt-5.6-sol",
  reasoningEffort: "high",
  workerModel: "gpt-5.6-terra",
  workerEffort: "medium",
  threads: 8
};

test("patchCodexConfig: empty source produces full managed config", () => {
  const out = patchCodexConfig("", CFG);
  assert.match(out, /^model = "gpt-5.6-sol"\n/);
  assert.match(out, /model_reasoning_effort = "high"/);
  assert.match(out, /\[agents\]/);
  assert.match(out, /enabled = true/);
  assert.match(out, /max_concurrent_threads_per_session = 8/);
  assert.match(out, /default_subagent_model = "gpt-5.6-terra"/);
  assert.match(out, /default_subagent_reasoning_effort = "medium"/);
  assert.ok(out.endsWith("\n"));
});

test("patchCodexConfig: replaces existing managed values", () => {
  const src = 'model = "gpt-4o"\nmodel_reasoning_effort = "low"\n\n[agents]\nenabled = false\nmax_concurrent_threads_per_session = 2\n';
  const out = patchCodexConfig(src, CFG);
  assert.match(out, /model = "gpt-5.6-sol"/);
  assert.match(out, /model_reasoning_effort = "high"/);
  assert.match(out, /enabled = true/);
  assert.match(out, /max_concurrent_threads_per_session = 8/);
  assert.ok(!out.includes('model = "gpt-4o"'));
});

test("patchCodexConfig: preserves unrelated sections and keys", () => {
  const src = '# top comment\napi_key = "keep"\n\n[project]\nname = "demo"\n\n[agents]\n';
  const out = patchCodexConfig(src, CFG);
  assert.ok(out.includes('api_key = "keep"'));
  assert.ok(out.includes('[project]'));
  assert.ok(out.includes('name = "demo"'));
  assert.ok(!out.includes('"gpt-4o"'));
});

test("patchCodexConfig: adds [agents] when missing", () => {
  const src = 'model = "x"\n';
  const out = patchCodexConfig(src, CFG);
  assert.match(out, /\[agents\]/);
  assert.ok(out.indexOf("[agents]") > out.indexOf("model ="));
});

test("patchCodexConfig: normalizes CRLF and collapses newline runs", () => {
  const src = "model = \"a\"\r\n\r\n\r\n[agents]\r\nenabled = true\r\n";
  const out = patchCodexConfig(src, CFG);
  assert.ok(!out.includes("\r"));
  assert.ok(!out.includes("\n\n\n"));
});

test("patchAgentToml: replaces model and effort", () => {
  const src = 'name = "pm"\nmodel = "old"\nmodel_reasoning_effort = "low"\ndeveloper_instructions = """\nbody\n"""\n';
  const out = patchAgentToml(src, { model: "gpt-5.6-sol", effort: "high", languageInstruction: "EN" });
  assert.match(out, /model = "gpt-5.6-sol"/);
  assert.match(out, /model_reasoning_effort = "high"/);
  assert.ok(!out.includes('model = "old"'));
});

test("patchAgentToml: inserts missing keys before developer_instructions", () => {
  const src = 'name = "pm"\ndeveloper_instructions = """\nbody\n"""\n';
  const out = patchAgentToml(src, { model: "m", effort: "e", languageInstruction: "EN" });
  const modelIdx = out.indexOf('model = "m"');
  const instrIdx = out.indexOf("developer_instructions");
  assert.ok(modelIdx >= 0 && modelIdx < instrIdx);
  const effortIdx = out.indexOf('model_reasoning_effort = "e"');
  assert.ok(effortIdx >= 0 && effortIdx < instrIdx);
});

test("patchAgentToml: injects APF_LANGUAGE_POLICY exactly once", () => {
  const src = 'name = "pm"\nmodel = "a"\ndeveloper_instructions = """\nbody\n"""\n';
  const once = patchAgentToml(src, { model: "m", effort: "e", languageInstruction: "RU POL" });
  assert.equal(once.match(/\[APF_LANGUAGE_POLICY\]/g).length, 1);
  assert.ok(once.includes("[APF_LANGUAGE_POLICY] RU POL"));
  const twice = patchAgentToml(once, { model: "m", effort: "e", languageInstruction: "RU POL" });
  assert.equal(twice.match(/\[APF_LANGUAGE_POLICY\]/g).length, 1);
  assert.equal(twice.match(/RU POL/g).length, 1);
});

test("patchAgentToml: preserves developer_instructions body", () => {
  const src = 'name = "pm"\nmodel = "a"\ndeveloper_instructions = """\nKEEP ME\n"""\n';
  const out = patchAgentToml(src, { model: "m", effort: "e", languageInstruction: "L" });
  assert.ok(out.includes("KEEP ME"));
});
