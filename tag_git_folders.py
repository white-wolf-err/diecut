#!/usr/bin/env python3
"""Assign folder-git (.directory) to folders whose name contains 'git' as a word token.

Examples matched:     git, git-repos, my-git, git repos, foo_git, git.backup
Examples NOT matched: digital, github, .github, legitimate
"""

from __future__ import annotations

import argparse
import os
import pathlib
import re
import shutil
import subprocess

GIT_TOKEN_RE = re.compile(r"(?:^|[\s_\-.])git(?:$|[\s_\-.])", re.IGNORECASE)
SKIP_DIRS = {
    ".git",
    ".cache",
    ".local",
    ".cargo",
    ".rustup",
    ".npm",
    ".t3",
    ".var",
    ".mozilla",
    ".pki",
    ".ssh",
    ".agents",
    ".claude",
    ".copilot",
    ".gemini",
    ".antigravity-ide",
    ".vscode",
    ".vscode-shared",
    "node_modules",
    "__pycache__",
}


def find_matches(root: pathlib.Path, max_depth: int) -> list[pathlib.Path]:
    matches: list[pathlib.Path] = []
    root_depth = len(root.parts)
    for dirpath, dirnames, _ in os.walk(root):
        cur = pathlib.Path(dirpath)
        depth = len(cur.parts) - root_depth
        dirnames[:] = [d for d in sorted(dirnames) if d not in SKIP_DIRS]
        if depth >= max_depth:
            dirnames[:] = []
        if cur == root:
            continue
        if GIT_TOKEN_RE.search(cur.name):
            matches.append(cur)
    return matches


def apply_git_icon(folder: pathlib.Path, dry_run: bool) -> str:
    df = folder / ".directory"
    if df.exists():
        txt = df.read_text(encoding="utf-8", errors="replace")
        if "Icon=folder-git" in txt:
            status = "already set"
        elif re.search(r"^Icon=folder\s*$", txt, re.MULTILINE):
            status = "update Icon=folder -> Icon=folder-git"
            if not dry_run:
                df.write_text(re.sub(r"^Icon=folder\s*$", "Icon=folder-git", txt, flags=re.MULTILINE), encoding="utf-8")
        else:
            return f"SKIP (custom .directory): {folder}"
    else:
        status = "write .directory -> Icon=folder-git"
        if not dry_run:
            df.write_text("[Desktop Entry]\nIcon=folder-git\n", encoding="utf-8")

    # Keep GVfs metadata in sync so Nautilus (which ignores .directory) shows the icon too.
    if not dry_run and shutil.which("gio"):
        subprocess.run(["gio", "set", str(folder), "metadata::custom-icon-name", "folder-git"], check=False)
        status += " (+ synced GVfs metadata for Nautilus)"

    return f"{'[DRY] ' if dry_run else ''}{status}: {folder}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Tag folders containing 'git' as a word with Icon=folder-git.")
    parser.add_argument("root", nargs="?", type=pathlib.Path, default=pathlib.Path.home())
    parser.add_argument("--max-depth", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    matches = find_matches(args.root.resolve(), args.max_depth)
    if not matches:
        print(f"No matching folders under {args.root}")
        return 0
    for folder in matches:
        print(apply_git_icon(folder, args.dry_run))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
