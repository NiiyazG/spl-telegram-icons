#!/usr/bin/env bash
set -euo pipefail
SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"
TARGET="$HERMES_HOME/skills/telegram-sticker-publisher"
mkdir -p "$(dirname "$TARGET")"
if [[ "$SOURCE_DIR" == "$TARGET" ]]; then
  echo "Skill is already installed at $TARGET"
  exit 0
fi
rm -rf "$TARGET"
cp -R "$SOURCE_DIR" "$TARGET"
echo "Installed: $TARGET"
echo "Invoke with: /telegram-sticker-publisher"
