import { test } from "node:test";
import assert from "node:assert/strict";
import { STRINGS, s } from "../../lib/i18n.mjs";

test("every English string exists in Russian", () => {
  for (const key of Object.keys(STRINGS.en)) {
    assert.ok(STRINGS.ru[key], `missing ru key: ${key}`);
  }
});

test("s returns exact strings for both locales", () => {
  assert.equal(s("en", "done"), "Installation completed.");
  assert.equal(s("ru", "done"), "Установка завершена.");
});

test("s falls back to English for unknown locale", () => {
  assert.equal(s("de", "done"), "Installation completed.");
});

test("s falls back to English key when key missing", () => {
  assert.equal(s("ru", "no_such_key_xyz"), "no_such_key_xyz");
});

test("invalidChoice template replaces placeholders", () => {
  const en = s("en", "invalidChoice").replace("{min}", "1").replace("{max}", "3");
  assert.equal(en, "Enter a number from 1 to 3.");
});

test("locales do not mix prose languages", () => {
  const nameKeys = new Set(["languagePrompt", "languageRu", "languageEn", "impeccableLabel"]);
  // English strings should not contain Cyrillic outside of language names.
  for (const [key, value] of Object.entries(STRINGS.en)) {
    if (nameKeys.has(key)) continue;
    assert.ok(!/[\u0400-\u04FF]/.test(value), `en.${key} contains Cyrillic: ${value}`);
  }
  // Russian strings must be mostly Cyrillic (machine terms like "worker" stay latin).
  for (const [key, value] of Object.entries(STRINGS.ru)) {
    if (nameKeys.has(key)) continue;
    assert.ok(/[\u0400-\u04FF]/.test(value), `ru.${key} has no Cyrillic: ${value}`);
  }
});
