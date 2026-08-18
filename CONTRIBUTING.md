# Contributing to Autonomous Product Factory

Thanks for helping make APF better. This project is small but opinionated — please read the guidelines below before opening a pull request.

## Ground rules

- **The skill is the product.** Changes to `bundle/.agents/skills/autonomous-product-factory/` must preserve the core principles: evidence-gated PASS, bounded loops, author ≠ verifier, Planning Gate before implementation, runtime-managed services.
- **Deterministic over judgment.** Prefer machine-checkable validation scripts over prose instructions in the skill.
- **Backward compatible.** The installer must be able to `update` a project installed by an older version. Never break the `doctor` contract or the `settings.json` schema without a migration.
- **No silent scope.** If a change affects what gets installed into user projects, document it in `CHANGELOG.md`.

## Development setup

Prerequisites: Node.js ≥ 20, Python 3.9+.

```bash
git clone https://github.com/Astero81/ai-product-factory.git
cd ai-product-factory
npm install
```

There are no runtime dependencies — `npm install` only generates the lockfile.

## Validation

Run these before committing:

```bash
# 1. The Codex bundle must pass its own validator
python3 bundle/.agents/skills/autonomous-product-factory/scripts/validate_bundle.py bundle

# 2. Node unit + integration tests (TOML patching, i18n, installer, CLI end-to-end)
npm test

# 3. Python tests for all bundled scripts (validators, workflows, runtime service)
npm run test:python   # or: python3 -m unittest discover -s tests/python -p "test_*.py"

# 4. The package must pack cleanly
npm pack --dry-run

# 5. CLI entry points must parse
node --check bin/apf.mjs
```

The same checks run in CI on Node 20 and 22.

## Manual smoke test

```bash
# Install into a scratch project
mkdir -p /tmp/apf-test && cd /tmp/apf-test
node /path/to/ai-product-factory/bin/apf.mjs install --lang=en --skip-impeccable --yes
node /path/to/ai-product-factory/bin/apf.mjs doctor
```

`doctor` must exit 0 with `"ok": true`.

## Submitting changes

1. Open an issue first for non-trivial changes (bug fix, new gate, installer behavior).
2. Create a branch: `git checkout -b fix/description`.
3. Make surgical changes. Match existing style.
4. Run the validation steps above.
5. Open a pull request describing the change, the evidence you verified, and a CHANGELOG entry.

## Versioning

- The npm package version (`package.json`) is the release version. Bump it whenever the bundled skill changes.
- Tag releases as `v<version>` (e.g. `v2.7.0`); the `Publish to npm` workflow publishes on tag push.
- Keep `CHANGELOG.md` updated under Unreleased or the new version heading.

## License

By contributing you agree that your contributions are licensed under the [MIT License](LICENSE).
