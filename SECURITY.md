# Security Policy

## Reporting a vulnerability

Please do **not** open a public issue for security problems.

Instead, report privately via GitHub's vulnerability reporting flow:

**https://github.com/Astero81/ai-product-factory/security/advisories/new**

## What to include

- Affected version(s) and the package name (`autonomous-product-factory-codex-installer`);
- A description of the issue and its impact;
- Steps to reproduce, ideally with minimal proof-of-concept;
- Any suggested remediation (optional).

## Scope

This repository contains an installer CLI and a Codex skill bundle. Security-relevant areas include:

- anything the installer writes into a user's project (`.codex/`, `.agents/`, `AGENTS.md`, `.product-factory/`);
- command execution via `npm exec` (Impeccable installation);
- the runtime service manager's process/port handling;
- prompt/instruction injection resistance of the skill's user-facing layer.

## Response

I aim to acknowledge reports within 3 business days and to provide a status update within 7 business days. Security fixes are released as patch versions and announced in the [changelog](CHANGELOG.md).
