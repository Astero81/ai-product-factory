---
name: Bug report
about: Report a bug in the installer or the skill bundle
title: '[Bug] '
labels: bug
assignees: ''
---

**Describe the bug**
A clear and concise description of what the bug is.

**Steps to reproduce**
1. Command run (e.g. `npx autonomous-product-factory-codex-installer@latest install --lang=ru`)
2. Expected behavior
3. Actual behavior (paste the output, especially any `apf-codex doctor` report)

**Environment**
- OS: [e.g. Windows 11, macOS 14]
- Node.js version: `node --version`
- Installer version: `npm view autonomous-product-factory-codex-installer version`
- Codex version: [if relevant]

**Doctor report**
Run in the affected project and paste the JSON output:

```text
npx autonomous-product-factory-codex-installer doctor
```

**Additional context**
Any relevant files: `.product-factory/settings.json` (redact tokens), screenshots.
