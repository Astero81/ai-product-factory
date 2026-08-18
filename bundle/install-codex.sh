#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-.}"
SKIP_IMPECCABLE="${SKIP_IMPECCABLE:-0}"
BUNDLE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="$(cd "$TARGET" && pwd)"

echo "Installing Autonomous Product Factory v2.3 Codex Edition into $TARGET"

PYTHON="$(command -v python3 || command -v python || true)"
[[ -n "$PYTHON" ]] || { echo "Python 3 not found." >&2; exit 1; }

if [[ "$SKIP_IMPECCABLE" != "1" ]]; then
  "$PYTHON" "$BUNDLE/install-impeccable-latest.py" --target "$TARGET"
fi

SRC_SKILL="$BUNDLE/.agents/skills/autonomous-product-factory"
DST_SKILL="$TARGET/.agents/skills/autonomous-product-factory"
SRC_AGENTS="$BUNDLE/.codex/agents"
DST_AGENTS="$TARGET/.codex/agents"

mkdir -p "$(dirname "$DST_SKILL")" "$DST_AGENTS"

if [[ "$BUNDLE" == "$TARGET" ]]; then
  echo "Bundle is already extracted in the target project; using in-place installation."
  [[ -f "$DST_SKILL/SKILL.md" ]] || { echo "Missing in-place SKILL.md" >&2; exit 1; }
else
  rm -rf "$DST_SKILL"
  cp -R "$SRC_SKILL" "$DST_SKILL"
  cp -f "$SRC_AGENTS"/*.toml "$DST_AGENTS"/
fi

if [[ ! -f "$TARGET/.codex/config.toml" ]]; then
  mkdir -p "$TARGET/.codex"
  cp "$BUNDLE/.codex/config.example.toml" "$TARGET/.codex/config.toml"
  echo "Created .codex/config.toml"
else
  echo "Existing .codex/config.toml left unchanged."
fi

if [[ ! -f "$TARGET/AGENTS.md" ]]; then
  cp "$BUNDLE/AGENTS.product-factory.md" "$TARGET/AGENTS.md"
  echo "Created AGENTS.md"
else
  echo "Existing AGENTS.md left unchanged."
fi

"$PYTHON" "$DST_SKILL/scripts/validate_bundle.py" "$TARGET"
if [[ "$SKIP_IMPECCABLE" != "1" ]]; then
  "$PYTHON" "$DST_SKILL/scripts/check_impeccable.py" "$TARGET"
fi

echo
echo "Installation complete."
echo "Restart Codex if it was open."
echo "In Codex run /hooks and approve the Impeccable project hook."
echo 'Invoke via /skills or $autonomous-product-factory.'
