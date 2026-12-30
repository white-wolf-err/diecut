#!/usr/bin/env bash
set -euo pipefail

# diecut installer — interactive by default on a TTY, scriptable via flags / --yes.

REPO_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PRESETS_DIR="${REPO_ROOT}/presets"
XDG_DATA_HOME="${XDG_DATA_HOME:-${HOME}/.local/share}"
XDG_CONFIG_HOME="${XDG_CONFIG_HOME:-${HOME}/.config}"

VARIANT="both"
VARIANT_SET=0
PRESET="tokyo-night"
PRESET_SET=0
CONFIG_PATH=""
INSTALL_DIR="${XDG_DATA_HOME}/icons"
INSTALL_MODE="symlink"
MODE_SET=0
WITH_GENERATED="auto"     # auto | yes | no
REBUILD_GENERATED=0
ACTIVATE="none"           # none | papercraft | arcade
ACTIVATE_SET=0
SAVE_CONFIG=0
SAVE_CONFIG_SET=0
UPDATE_CACHE=1
TOUCH_COSMIC=0
UNINSTALL=0
DRY_RUN=0
ASSUME_YES=0
PAPIRUS_DIR=""

usage() {
  cat <<'EOF'
Usage: ./install.sh [OPTIONS]

Interactive by default when run in a terminal without --yes.
Builds diecut icon themes from this repository, optionally generates the full
6,230+ icon Papirus/Arcade base set, installs into your icons directory, and
can activate the theme in existing GTK/Qt/KDE configs.

Options:
  -y, --yes, --non-interactive   Run without prompts using flags/defaults
      --variant {papercraft,arcade,both}
                                 Variant(s) to build and install (default: both)
      --preset SLUG              Preset in presets/ (default: tokyo-night)
      --config PATH              Custom diecut.toml (overrides --preset)
      --install-dir PATH         Target icons dir (default: ~/.local/share/icons)
      --mode {symlink,copy}      Install by symlinking dist/ or copying (default: symlink)
      --copy                     Shorthand for --mode copy
      --with-generated           Include generated/ (generates from Papirus if absent)
      --no-generated             Build handcrafted overrides only
      --rebuild-generated        Force regenerating generated/ from Papirus
      --papirus-dir PATH         Path to Papirus theme dir (auto-detected if omitted)
      --save-config              Copy selected config to ~/.config/diecut/diecut.toml
      --activate {none,papercraft,arcade}
                                 Set active icon theme in existing desktop configs
      --cosmic                   Also update libcosmic icon_theme when activating
      --no-cache                 Skip gtk-update-icon-cache / gtk4-update-icon-cache
      --uninstall                Remove diecut-papercraft / diecut-arcade from --install-dir
      --dry-run                  Show planned commands without making changes
  -h, --help                     Show this help message

Examples:
  ./install.sh
  ./install.sh --yes --preset nord --with-generated --activate arcade
  ./install.sh --yes --config ~/.config/diecut/diecut.toml --copy --install-dir ~/.local/share/icons
  ./install.sh --uninstall
EOF
}

die() {
  printf 'Error: %s\n' "$*" >&2
  exit 1
}

info() { printf '[diecut] %s\n' "$*"; }
warn() { printf '[warn]   %s\n' "$*" >&2; }

run_cmd() {
  if [[ "$DRY_RUN" -eq 1 ]]; then
    printf '[dry-run]'
    for arg in "$@"; do
      printf ' %q' "$arg"
    done
    printf '\n'
    return 0
  fi
  "$@"
}

# Parse CLI flags
while [[ $# -gt 0 ]]; do
  case "$1" in
    -y|--yes|--non-interactive)
      ASSUME_YES=1
      shift
      ;;
    --variant)
      [[ $# -ge 2 ]] || die "--variant requires a value"
      VARIANT="$2"
      VARIANT_SET=1
      shift 2
      ;;
    --preset)
      [[ $# -ge 2 ]] || die "--preset requires a value"
      PRESET="$2"
      PRESET_SET=1
      shift 2
      ;;
    --config)
      [[ $# -ge 2 ]] || die "--config requires a path"
      CONFIG_PATH="$2"
      shift 2
      ;;
    --install-dir)
      [[ $# -ge 2 ]] || die "--install-dir requires a path"
      INSTALL_DIR="$2"
      shift 2
      ;;
    --mode)
      [[ $# -ge 2 ]] || die "--mode requires symlink or copy"
      INSTALL_MODE="$2"
      MODE_SET=1
      shift 2
      ;;
    --copy)
      INSTALL_MODE="copy"
      MODE_SET=1
      shift
      ;;
    --with-generated)
      WITH_GENERATED="yes"
      shift
      ;;
    --no-generated)
      WITH_GENERATED="no"
      shift
      ;;
    --rebuild-generated)
      WITH_GENERATED="yes"
      REBUILD_GENERATED=1
      shift
      ;;
    --papirus-dir)
      [[ $# -ge 2 ]] || die "--papirus-dir requires a path"
      PAPIRUS_DIR="$2"
      shift 2
      ;;
    --save-config)
      SAVE_CONFIG=1
      SAVE_CONFIG_SET=1
      shift
      ;;
    --activate)
      [[ $# -ge 2 ]] || die "--activate requires none, papercraft, or arcade"
      ACTIVATE="$2"
      ACTIVATE_SET=1
      shift 2
      ;;
    --cosmic)
      TOUCH_COSMIC=1
      shift
      ;;
    --no-cache)
      UPDATE_CACHE=0
      shift
      ;;
    --uninstall)
      UNINSTALL=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      die "Unknown option: $1 (try --help)"
      ;;
  esac
done

case "$VARIANT" in
  papercraft|arcade|both) ;;
  *) die "Invalid --variant '$VARIANT' (expected papercraft, arcade, or both)" ;;
esac

case "$INSTALL_MODE" in
  symlink|copy) ;;
  *) die "Invalid --mode '$INSTALL_MODE' (expected symlink or copy)" ;;
esac

case "$ACTIVATE" in
  none|papercraft|arcade) ;;
  *) die "Invalid --activate '$ACTIVATE' (expected none, papercraft, or arcade)" ;;
esac

if [[ "$PRESET_SET" -eq 1 && -n "$CONFIG_PATH" ]]; then
  die "Use either --preset or --config, not both."
fi

# Detect distro family for helpful install hints (never runs sudo automatically).
PKG_FAMILY="generic"
if [[ -r /etc/os-release ]]; then
  # shellcheck disable=SC1091
  . /etc/os-release
  os_id="${ID:-} ${ID_LIKE:-}"
  case "$os_id" in
    *arch*|*cachyos*|*manjaro*|*endeavouros*) PKG_FAMILY="arch" ;;
    *debian*|*ubuntu*|*pop*|*mint*) PKG_FAMILY="debian" ;;
    *fedora*|*rhel*|*centos*|*nobara*) PKG_FAMILY="fedora" ;;
    *suse*|*opensuse*) PKG_FAMILY="suse" ;;
  esac
fi

pkg_hint() {
  local what="$1"
  case "${PKG_FAMILY}:${what}" in
    arch:python)   echo "sudo pacman -S python" ;;
    debian:python) echo "sudo apt install python3" ;;
    fedora:python) echo "sudo dnf install python3" ;;
    suse:python)   echo "sudo zypper install python311" ;;
    arch:rsvg)     echo "sudo pacman -S librsvg" ;;
    debian:rsvg)   echo "sudo apt install librsvg2-bin" ;;
    fedora:rsvg)   echo "sudo dnf install librsvg2-tools" ;;
    suse:rsvg)     echo "sudo zypper install librsvg" ;;
    arch:papirus)  echo "sudo pacman -S papirus-icon-theme" ;;
    debian:papirus) echo "sudo apt install papirus-icon-theme" ;;
    fedora:papirus) echo "sudo dnf install papirus-icon-theme" ;;
    suse:papirus)  echo "sudo zypper install papirus-icon-theme" ;;
    arch:cache)    echo "sudo pacman -S gtk-update-icon-cache" ;;
    debian:cache)  echo "sudo apt install libgtk-3-bin" ;;
    fedora:cache)  echo "sudo dnf install gtk3" ;;
    suse:cache)    echo "sudo zypper install gtk3-tools" ;;
    *)
      case "$what" in
        python)  echo "Install Python 3.11+ from your distro package manager" ;;
        rsvg)    echo "Install librsvg (provides rsvg-convert)" ;;
        papirus) echo "Install papirus-icon-theme" ;;
        cache)   echo "Install gtk-update-icon-cache (optional)" ;;
      esac
      ;;
  esac
}

# Handle --uninstall cleanly without requiring Python/Papirus/rsvg.
if [[ "$UNINSTALL" -eq 1 ]]; then
  targets=()
  case "$VARIANT" in
    both) targets=("diecut-papercraft" "diecut-arcade") ;;
    papercraft) targets=("diecut-papercraft") ;;
    arcade) targets=("diecut-arcade") ;;
  esac
  for name in "${targets[@]}"; do
    dest="${INSTALL_DIR}/${name}"
    if [[ -L "$dest" ]]; then
      info "Removing symlink ${dest}"
      run_cmd rm -f "$dest"
    elif [[ -d "$dest" ]]; then
      if [[ -f "${dest}/index.theme" ]] && grep -q '^Name=diecut ' "${dest}/index.theme"; then
        info "Removing directory ${dest}"
        run_cmd rm -rf "$dest"
      else
        warn "Skipping ${dest}: exists and does not look like a diecut theme directory"
      fi
    else
      info "Not installed: ${dest}"
    fi
  done
  exit 0
fi

# 1. Check Python 3.11+ (required for stdlib tomllib).
PYTHON_BIN=""
for cand in python3 python; do
  if command -v "$cand" >/dev/null 2>&1; then
    if "$cand" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1; then
      PYTHON_BIN="$cand"
      break
    fi
  fi
done
if [[ -z "$PYTHON_BIN" ]]; then
  die "Python 3.11+ is required (for stdlib tomllib). Hint: $(pkg_hint python)"
fi
PY_VER="$("$PYTHON_BIN" -c 'import sys; print(f"{sys.version_info[0]}.{sys.version_info[1]}.{sys.version_info[2]}")')"
info "Python: ${PYTHON_BIN} (${PY_VER})"

# 2. Check optional tools & Papirus.
HAS_RSVG=0
if command -v rsvg-convert >/dev/null 2>&1; then
  HAS_RSVG=1
  info "rsvg-convert: found"
else
  info "rsvg-convert: not found (only needed to generate Arcade pixel icons; hint: $(pkg_hint rsvg))"
fi

HAS_GTK_CACHE=0
command -v gtk-update-icon-cache >/dev/null 2>&1 && HAS_GTK_CACHE=1
HAS_GTK4_CACHE=0
command -v gtk4-update-icon-cache >/dev/null 2>&1 && HAS_GTK4_CACHE=1
if [[ "$HAS_GTK_CACHE" -eq 0 && "$UPDATE_CACHE" -eq 1 ]]; then
  info "gtk-update-icon-cache: not found (optional; hint: $(pkg_hint cache))"
fi

FOUND_PAPIRUS=""
if [[ -n "$PAPIRUS_DIR" ]]; then
  if [[ -d "${PAPIRUS_DIR%/}/64x64" ]]; then
    FOUND_PAPIRUS="${PAPIRUS_DIR%/}"
  elif [[ -d "$PAPIRUS_DIR" && "$(basename "$PAPIRUS_DIR")" == "64x64" ]]; then
    FOUND_PAPIRUS="$(dirname "$PAPIRUS_DIR")"
  else
    die "Specified --papirus-dir does not contain 64x64/: ${PAPIRUS_DIR}"
  fi
else
  for cand in \
    "${XDG_DATA_HOME}/icons/Papirus" \
    "${HOME}/.local/share/icons/Papirus" \
    "/usr/share/icons/Papirus" \
    "/usr/local/share/icons/Papirus"; do
    if [[ -d "${cand}/64x64" ]]; then
      FOUND_PAPIRUS="$cand"
      break
    fi
  done
fi
if [[ -n "$FOUND_PAPIRUS" ]]; then
  info "Papirus: ${FOUND_PAPIRUS}"
else
  info "Papirus: not found (optional; needed only for full 6,230+ icon base; hint: $(pkg_hint papirus))"
fi

HAS_GEN_PAP=0
[[ -d "${REPO_ROOT}/generated/papercraft/apps" ]] && HAS_GEN_PAP=1
HAS_GEN_ARC=0
[[ -d "${REPO_ROOT}/generated/arcade/apps" ]] && HAS_GEN_ARC=1

# 3. Interactive prompts (only when stdin is a TTY and --yes was not passed).
INTERACTIVE=0
if [[ "$ASSUME_YES" -eq 0 && -t 0 ]]; then
  INTERACTIVE=1
fi

prompt_choice() {
  local prompt="$1"
  local default="$2"
  shift 2
  local reply=""
  printf '%s [%s]: ' "$prompt" "$default" >&2
  read -r reply || true
  if [[ -z "$reply" ]]; then
    printf '%s' "$default"
  else
    printf '%s' "$reply"
  fi
}

prompt_yn() {
  local prompt="$1"
  local default="$2" # y | n
  local hint="[y/N]"
  [[ "$default" == "y" ]] && hint="[Y/n]"
  local reply=""
  printf '%s %s: ' "$prompt" "$hint" >&2
  read -r reply || true
  reply="${reply,,}"
  if [[ -z "$reply" ]]; then
    [[ "$default" == "y" ]] && return 0 || return 1
  fi
  [[ "$reply" == "y" || "$reply" == "yes" ]]
}

if [[ "$INTERACTIVE" -eq 1 ]]; then
  printf '\n--- diecut interactive setup ---\n' >&2

  if [[ "$VARIANT_SET" -eq 0 ]]; then
    while true; do
      ans="$(prompt_choice "Variant to build (both / papercraft / arcade)" "$VARIANT")"
      case "${ans,,}" in
        both|papercraft|arcade) VARIANT="${ans,,}"; break ;;
        *) warn "Enter both, papercraft, or arcade." ;;
      esac
    done
  fi

  if [[ -z "$CONFIG_PATH" && "$PRESET_SET" -eq 0 ]]; then
    preset_list=()
    while IFS= read -r f; do
      preset_list+=("$(basename "$f" .toml)")
    done < <(find "$PRESETS_DIR" -maxdepth 1 -name '*.toml' | sort)

    printf 'Available presets:\n' >&2
    for i in "${!preset_list[@]}"; do
      printf '  %d) %s\n' "$((i + 1))" "${preset_list[$i]}" >&2
    done
    printf '  c) Custom diecut.toml path\n' >&2
    while true; do
      ans="$(prompt_choice "Select preset number, name, or c" "tokyo-night")"
      if [[ "$ans" == "c" || "$ans" == "C" ]]; then
        custom="$(prompt_choice "Path to diecut.toml" "${XDG_CONFIG_HOME}/diecut/diecut.toml")"
        [[ -f "$custom" ]] || { warn "File not found: $custom"; continue; }
        CONFIG_PATH="$custom"
        break
      elif [[ "$ans" =~ ^[0-9]+$ ]] && (( ans >= 1 && ans <= ${#preset_list[@]} )); then
        PRESET="${preset_list[$((ans - 1))]}"
        break
      elif [[ -f "${PRESETS_DIR}/${ans}.toml" ]]; then
        PRESET="$ans"
        break
      else
        warn "Unknown preset: $ans"
      fi
    done
  fi

  if [[ "$WITH_GENERATED" == "auto" ]]; then
    if [[ "$HAS_GEN_PAP" -eq 1 ]] && { [[ "$VARIANT" == "papercraft" ]] || [[ "$HAS_GEN_ARC" -eq 1 ]]; }; then
      if prompt_yn "Use existing generated/ full icon set (~6,230 icons)?" "y"; then
        WITH_GENERATED="yes"
      else
        WITH_GENERATED="no"
      fi
    elif [[ -n "$FOUND_PAPIRUS" ]]; then
      if prompt_yn "Generate full 6,230+ icon base from Papirus now?" "y"; then
        WITH_GENERATED="yes"
      else
        WITH_GENERATED="no"
      fi
    else
      printf 'Papirus not found — building handcrafted overrides (47 Papercraft / 41 Arcade).\n' >&2
      WITH_GENERATED="no"
    fi
  fi

  if [[ "$MODE_SET" -eq 0 ]]; then
    while true; do
      ans="$(prompt_choice "Install mode in ${INSTALL_DIR} (symlink / copy)" "$INSTALL_MODE")"
      case "${ans,,}" in
        symlink|copy) INSTALL_MODE="${ans,,}"; break ;;
        *) warn "Enter symlink or copy." ;;
      esac
    done
  fi

  if [[ "$SAVE_CONFIG_SET" -eq 0 ]]; then
    if prompt_yn "Save chosen palette to ${XDG_CONFIG_HOME}/diecut/diecut.toml?" "n"; then
      SAVE_CONFIG=1
    fi
  fi

  if [[ "$ACTIVATE_SET" -eq 0 ]]; then
    default_act="papercraft"
    [[ "$VARIANT" == "arcade" ]] && default_act="arcade"
    while true; do
      ans="$(prompt_choice "Activate theme in existing GTK/Qt/KDE configs (none / papercraft / arcade)" "$default_act")"
      case "${ans,,}" in
        none|papercraft|arcade) ACTIVATE="${ans,,}"; break ;;
        *) warn "Enter none, papercraft, or arcade." ;;
      esac
    done
  fi
fi

# Resolve config file path.
if [[ -n "$CONFIG_PATH" ]]; then
  RESOLVED_CONFIG="$CONFIG_PATH"
else
  RESOLVED_CONFIG="${PRESETS_DIR}/${PRESET}.toml"
fi
[[ -f "$RESOLVED_CONFIG" ]] || die "Config file not found: ${RESOLVED_CONFIG}"

# Validate --activate compatibility.
if [[ "$ACTIVATE" != "none" && "$VARIANT" != "both" && "$ACTIVATE" != "$VARIANT" ]]; then
  die "Cannot --activate '${ACTIVATE}' when only building --variant '${VARIANT}'."
fi

# Resolve WITH_GENERATED=auto for non-interactive runs.
if [[ "$WITH_GENERATED" == "auto" ]]; then
  if [[ "$HAS_GEN_PAP" -eq 1 ]] && { [[ "$VARIANT" == "papercraft" ]] || [[ "$HAS_GEN_ARC" -eq 1 ]]; }; then
    WITH_GENERATED="yes"
  else
    WITH_GENERATED="no"
  fi
fi

# 4. Generate Papirus / Arcade base templates if needed.
NEED_GEN_PAP=0
NEED_GEN_ARC=0
if [[ "$WITH_GENERATED" == "yes" ]]; then
  if [[ "$REBUILD_GENERATED" -eq 1 || "$HAS_GEN_PAP" -eq 0 ]]; then
    NEED_GEN_PAP=1
  fi
  if [[ "$VARIANT" == "arcade" || "$VARIANT" == "both" ]]; then
    if [[ "$REBUILD_GENERATED" -eq 1 || "$HAS_GEN_ARC" -eq 0 ]]; then
      NEED_GEN_ARC=1
    fi
  fi
fi

if [[ "$NEED_GEN_PAP" -eq 1 ]]; then
  if [[ -z "$FOUND_PAPIRUS" ]]; then
    die "Cannot generate full base without Papirus. Hint: $(pkg_hint papirus) (or pass --no-generated / --papirus-dir)."
  fi
  info "Converting Papirus icons from ${FOUND_PAPIRUS} -> generated/papercraft/ ..."
  run_cmd "$PYTHON_BIN" "${REPO_ROOT}/convert_papirus.py" --all \
    --papirus-dir "$FOUND_PAPIRUS" \
    --contexts apps places mimetypes devices emblems
fi

if [[ "$NEED_GEN_ARC" -eq 1 ]]; then
  if [[ "$HAS_RSVG" -eq 0 ]]; then
    if [[ "$VARIANT" == "both" && "$REBUILD_GENERATED" -eq 0 ]]; then
      warn "rsvg-convert missing ($(pkg_hint rsvg)); skipping Arcade generated base — building Arcade handcrafted overrides only."
      BUILD_ARC_SEPARATE=1
    else
      die "rsvg-convert is required to generate Arcade templates. Hint: $(pkg_hint rsvg)"
    fi
  else
    info "Generating borderless 24x24 Arcade templates -> generated/arcade/ ..."
    run_cmd "$PYTHON_BIN" "${REPO_ROOT}/build_arcade.py" --all --grid 24
  fi
fi

# 5. Optional: save chosen config to ~/.config/diecut/diecut.toml.
if [[ "$SAVE_CONFIG" -eq 1 ]]; then
  cfg_dest="${XDG_CONFIG_HOME}/diecut/diecut.toml"
  src_real="$(readlink -f "$RESOLVED_CONFIG")"
  dst_real="$(readlink -f "$cfg_dest" 2>/dev/null || printf '%s' "$cfg_dest")"
  if [[ "$src_real" != "$dst_real" ]]; then
    run_cmd mkdir -p "$(dirname "$cfg_dest")"
    if [[ -f "$cfg_dest" ]]; then
      info "Backing up existing ${cfg_dest} -> ${cfg_dest}.bak"
      run_cmd cp -a "$cfg_dest" "${cfg_dest}.bak"
    fi
    info "Saving palette config -> ${cfg_dest}"
    run_cmd cp "$RESOLVED_CONFIG" "$cfg_dest"
  fi
fi

# 6. Build theme(s) into dist/.
info "Linting templates..."
if [[ "$WITH_GENERATED" == "yes" && "${BUILD_ARC_SEPARATE:-0}" -eq 0 ]]; then
  run_cmd "$PYTHON_BIN" "${REPO_ROOT}/diecut.py" lint --variant "$VARIANT" --include-generated
else
  run_cmd "$PYTHON_BIN" "${REPO_ROOT}/diecut.py" lint --variant "$VARIANT"
fi

cache_flag=()
[[ "$UPDATE_CACHE" -eq 1 && "$HAS_GTK_CACHE" -eq 1 ]] && cache_flag=(--cache)

info "Building diecut (${VARIANT}) with $(basename "$RESOLVED_CONFIG") ..."
if [[ "${BUILD_ARC_SEPARATE:-0}" -eq 1 ]]; then
  run_cmd "$PYTHON_BIN" "${REPO_ROOT}/diecut.py" --config "$RESOLVED_CONFIG" build \
    --variant papercraft --include-generated "${cache_flag[@]}"
  run_cmd "$PYTHON_BIN" "${REPO_ROOT}/diecut.py" --config "$RESOLVED_CONFIG" build \
    --variant arcade "${cache_flag[@]}"
else
  gen_flag=()
  [[ "$WITH_GENERATED" == "yes" ]] && gen_flag=(--include-generated)
  run_cmd "$PYTHON_BIN" "${REPO_ROOT}/diecut.py" --config "$RESOLVED_CONFIG" build \
    --variant "$VARIANT" "${gen_flag[@]}" "${cache_flag[@]}"
fi

# 7. Install into INSTALL_DIR.
install_variants=()
case "$VARIANT" in
  both) install_variants=("diecut-papercraft" "diecut-arcade") ;;
  papercraft) install_variants=("diecut-papercraft") ;;
  arcade) install_variants=("diecut-arcade") ;;
esac

run_cmd mkdir -p "$INSTALL_DIR"
for name in "${install_variants[@]}"; do
  src="${REPO_ROOT}/dist/${name}"
  dest="${INSTALL_DIR}/${name}"
  if [[ "$INSTALL_MODE" == "symlink" ]]; then
    info "Linking ${dest} -> ${src}"
    run_cmd ln -sfn "$src" "$dest"
  else
    info "Copying ${src} -> ${dest}"
    run_cmd rm -rf "$dest"
    run_cmd cp -a "$src" "$dest"
  fi
  if [[ "$UPDATE_CACHE" -eq 1 && "$HAS_GTK4_CACHE" -eq 1 ]]; then
    run_cmd gtk4-update-icon-cache -q -f -t "$dest" || true
  fi
done

# 8. Optional activation in existing desktop configs.
if [[ "$ACTIVATE" != "none" ]]; then
  THEME_NAME="diecut-${ACTIVATE}"
  info "Activating ${THEME_NAME} in existing desktop configs..."

  if command -v gsettings >/dev/null 2>&1; then
    if gsettings writable org.gnome.desktop.interface icon-theme >/dev/null 2>&1; then
      run_cmd gsettings set org.gnome.desktop.interface icon-theme "$THEME_NAME"
    fi
  fi

  if [[ "$DRY_RUN" -eq 1 ]]; then
    for f in \
      "${XDG_CONFIG_HOME}/gtk-3.0/settings.ini" \
      "${XDG_CONFIG_HOME}/gtk-4.0/settings.ini" \
      "${XDG_CONFIG_HOME}/qt5ct/qt5ct.conf" \
      "${XDG_CONFIG_HOME}/qt6ct/qt6ct.conf" \
      "${XDG_CONFIG_HOME}/kdeglobals"; do
      [[ -f "$f" ]] && printf '[dry-run] update icon theme in %s -> %s\n' "$f" "$THEME_NAME"
    done
  else
    "$PYTHON_BIN" - "$XDG_CONFIG_HOME" "$THEME_NAME" "$TOUCH_COSMIC" <<'PYEOF'
import pathlib, sys

xdg = pathlib.Path(sys.argv[1])
theme = sys.argv[2]
touch_cosmic = sys.argv[3] == "1"

targets = [
    (xdg / "gtk-3.0/settings.ini", "Settings", "gtk-icon-theme-name"),
    (xdg / "gtk-4.0/settings.ini", "Settings", "gtk-icon-theme-name"),
    (xdg / "qt5ct/qt5ct.conf", "Appearance", "icon_theme"),
    (xdg / "qt6ct/qt6ct.conf", "Appearance", "icon_theme"),
    (xdg / "kdeglobals", "Icons", "Theme"),
]

for path, section, key in targets:
    if not path.is_file():
        continue
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    header = f"[{section}]"
    in_sec = False
    sec_found = False
    updated = False
    out = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            if in_sec and not updated:
                out.append(f"{key}={theme}\n")
                updated = True
            in_sec = stripped == header
            if in_sec:
                sec_found = True
            out.append(line)
            continue
        if in_sec and stripped.startswith(f"{key}") and "=" in stripped:
            lhs = stripped.split("=", 1)[0].strip()
            if lhs == key:
                out.append(f"{key}={theme}\n")
                updated = True
                continue
        out.append(line)
    if in_sec and not updated:
        out.append(f"{key}={theme}\n")
        updated = True
    if not sec_found:
        if out and not out[-1].endswith("\n"):
            out[-1] += "\n"
        out.append(f"\n{header}\n{key}={theme}\n")
    new_text = "".join(out)
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")
        print(f"  updated {path}")

if touch_cosmic:
    cosmic_root = xdg / "cosmic"
    if cosmic_root.is_dir():
        for f in sorted(cosmic_root.glob("*/v2/icon_theme")):
            if not f.is_file():
                continue
            bak = f.with_suffix(".bak")
            if not bak.exists():
                bak.write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
            f.write_text(f'"{theme}"\n', encoding="utf-8")
            print(f"  updated {f}")
PYEOF
  fi
fi

# 9. Final summary.
printf '\n'
info "Done!"
for name in "${install_variants[@]}"; do
  printf '  - %s -> %s/%s\n' "$name" "$INSTALL_DIR" "$name"
done
if [[ "$ACTIVATE" == "none" ]]; then
  printf '  Select one in your desktop settings (or re-run with --activate papercraft|arcade).\n'
else
  printf '  Activated: diecut-%s (reopen apps/launcher to flush cached icons).\n' "$ACTIVATE"
fi
if command -v flatpak >/dev/null 2>&1; then
  printf '  Flatpak tip: flatpak override --user --filesystem=xdg-data/icons:ro\n'
fi
