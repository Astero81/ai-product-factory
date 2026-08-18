# Localization Policy

Product Factory supports two complete user-facing languages:

- Russian (`ru`)
- English (`en`)

The installer writes the active language to `selected-language.md` and `.product-factory/settings.json`.

## What MUST follow the selected language

Use the selected language for:
- all direct conversation with the user;
- Execution Mode prompts;
- Adaptive Interview questions and option explanations;
- recommendations and tradeoff explanations;
- lifecycle/gate summaries;
- Product Factory status views;
- subagent natural-language reports returned to the parent;
- Product Brief / PRD / Functional Specification / UX Specification;
- Design Direction descriptions;
- architecture/security/NFR/release documents;
- error explanations and recovery summaries.

## What remains stable / untranslated

Keep these in their canonical form:
- code;
- identifiers;
- file names/paths;
- command lines;
- API endpoints;
- library/framework names;
- JSON/TOML/YAML keys;
- machine status IDs such as `PASS`, `READY`, `BLOCKED`, `AI_DECIDE`.

When presenting a machine status to the user, localize the human explanation around it.

Example in Russian:

`PLANNING GATE: PASS — план декомпозиции проверен, блокирующих проблем нет.`

## Russian

Use natural professional Russian, not literal machine translation.
Use established technical terms when they are clearer: API, frontend, backend, runtime, rollback, deploy, gate, task contract, DAG may remain in Latin script when appropriate.
Avoid unnecessary Anglicisms when a clear Russian equivalent is better.

## English

Use concise professional product/engineering English.

## No language mixing

Do not alternate languages in the same user-facing section unless:
- quoting source/user text;
- showing code/commands/identifiers;
- the user explicitly requests bilingual output.

## Source material

When source documents use another language, preserve source quotations/identifiers as needed while explaining them in the selected language.
