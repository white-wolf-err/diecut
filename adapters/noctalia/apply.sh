#!/usr/bin/env bash
set -euo pipefail

# Point DIECUT_DIR at your clone if it lives somewhere else.
DIECUT_DIR="${DIECUT_DIR:-$HOME/Projects/diecut}"

"$DIECUT_DIR/diecut.py" build --variant both --include-generated --cache

if command -v gtk4-update-icon-cache >/dev/null 2>&1; then
  for theme in diecut-papercraft diecut-arcade; do
    if [ -d "$HOME/.local/share/icons/$theme" ]; then
      gtk4-update-icon-cache -f -t "$HOME/.local/share/icons/$theme" >/dev/null 2>&1 || true
    fi
  done
fi
