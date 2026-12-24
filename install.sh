#!/usr/bin/env bash
# stylemotion_ai installer: links every skill in skills/ into ~/.claude/skills/
# (so /harvest-ps1, /boxtale, /toon-ink, /graph ... are available directly) and runs kit/setup.sh.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
mkdir -p "$DEST"
for d in "$ROOT"/skills/*/; do
  name=$(basename "$d")
  if [ -e "$DEST/$name" ] && [ ! -L "$DEST/$name" ]; then
    echo "skip $name: $DEST/$name already exists and is not a link"
    continue
  fi
  ln -sfn "${d%/}" "$DEST/$name"
  echo "linked /$name"
done
bash "$ROOT/kit/setup.sh" "$@"
