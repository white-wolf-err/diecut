#!/usr/bin/env python3
"""Cross-distro icon theme switcher for diecut (and any Freedesktop icon theme).

Standalone Python 3.8+ standard-library tool — zero external Python dependencies
and zero imports from the rest of the repository. Supports GNOME, GTK 2/3/4,
KDE Plasma, Qt5/Qt6 (qt5ct/qt6ct), COSMIC (libcosmic), XFCE, Cinnamon, MATE,
LXQt, LXDE, xsettingsd, Flatpak icon overrides, and system-wide /etc defaults.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

USER_TARGETS: Tuple[str, ...] = (
    "gnome",
    "gtk2",
    "gtk3",
    "gtk4",
    "kde",
    "qt5",
    "qt6",
    "cosmic",
    "xfce",
    "cinnamon",
    "mate",
    "lxqt",
    "lxde",
    "xsettingsd",
)

OPT_IN_TARGETS: Tuple[str, ...] = ("flatpak",)
ALL_TARGETS: Tuple[str, ...] = USER_TARGETS + OPT_IN_TARGETS

DE_PROFILES: Dict[str, Tuple[str, ...]] = {
    "gnome": ("gnome", "gtk2", "gtk3", "gtk4"),
    "ubuntu": ("gnome", "gtk2", "gtk3", "gtk4", "qt5", "qt6"),
    "pop": ("gnome", "gtk2", "gtk3", "gtk4", "cosmic"),
    "budgie": ("gnome", "gtk2", "gtk3", "gtk4", "qt5", "qt6"),
    "kde": ("kde", "gtk3", "gtk4", "qt5", "qt6"),
    "plasma": ("kde", "gtk3", "gtk4", "qt5", "qt6"),
    "xfce": ("xfce", "gtk2", "gtk3", "gtk4", "qt5", "qt6"),
    "cinnamon": ("cinnamon", "gtk2", "gtk3", "gtk4", "qt5", "qt6"),
    "mate": ("mate", "gtk2", "gtk3", "gtk4", "qt5", "qt6"),
    "cosmic": ("cosmic", "gnome", "gtk3", "gtk4", "qt5", "qt6"),
    "lxqt": ("lxqt", "gtk2", "gtk3", "gtk4", "qt5", "qt6"),
    "lxde": ("lxde", "gtk2", "gtk3", "gtk4"),
    "wlroots": ("gnome", "gtk2", "gtk3", "gtk4", "qt5", "qt6", "xsettingsd"),
    "hyprland": ("gnome", "gtk2", "gtk3", "gtk4", "qt5", "qt6", "xsettingsd"),
    "sway": ("gnome", "gtk2", "gtk3", "gtk4", "qt5", "qt6", "xsettingsd"),
    "niri": ("gnome", "gtk2", "gtk3", "gtk4", "qt5", "qt6", "xsettingsd"),
    "river": ("gnome", "gtk2", "gtk3", "gtk4", "qt5", "qt6", "xsettingsd"),
    "i3": ("gnome", "gtk2", "gtk3", "gtk4", "qt5", "qt6", "xsettingsd"),
    "bspwm": ("gnome", "gtk2", "gtk3", "gtk4", "qt5", "qt6", "xsettingsd"),
    "awesome": ("gnome", "gtk2", "gtk3", "gtk4", "qt5", "qt6", "xsettingsd"),
    "openbox": ("gnome", "gtk2", "gtk3", "gtk4", "qt5", "qt6", "xsettingsd"),
    "labwc": ("gnome", "gtk2", "gtk3", "gtk4", "qt5", "qt6", "xsettingsd"),
}

COSMIC_ACTIVE_DIRS: Tuple[str, ...] = (
    "com.system76.CosmicTheme.Dark",
    "com.system76.CosmicTheme.Dark.Builder",
    "com.system76.CosmicTheme.Light",
    "com.system76.CosmicTheme.Light.Builder",
)

THEME_SHORTHANDS: Dict[str, str] = {
    "papercraft": "diecut-papercraft",
    "arcade": "diecut-arcade",
}

MAX_BACKUPS = 30
SUBCOMMANDS = frozenset({"set", "toggle", "status", "list", "backups", "restore"})
_VALID_THEME_RE = re.compile(r"^[^/\\\x00-\x1f]+$")
_NON_ICON_THEMES = frozenset({"default", "hicolor", "locolor"})


@dataclass
class ThemeInfo:
    name: str
    path: pathlib.Path
    scope: str  # "user" | "system"
    display_name: str
    comment: str
    inherits: List[str]
    is_symlink: bool
    resolved_path: pathlib.Path
    contexts: List[str]
    is_diecut: bool


@dataclass
class TargetResult:
    target: str
    kind: str
    status: str  # "updated" | "unchanged" | "skipped" | "failed" | "planned"
    detail: str
    previous: Optional[str] = None
    current: Optional[str] = None


# ---------------------------------------------------------------------------
# Environment, distro, and desktop detection
# ---------------------------------------------------------------------------

def xdg_config_home() -> pathlib.Path:
    env = os.environ.get("XDG_CONFIG_HOME")
    return pathlib.Path(env) if env else pathlib.Path.home() / ".config"


def xdg_data_home() -> pathlib.Path:
    env = os.environ.get("XDG_DATA_HOME")
    return pathlib.Path(env) if env else pathlib.Path.home() / ".local" / "share"


def xdg_state_home() -> pathlib.Path:
    env = os.environ.get("XDG_STATE_HOME")
    return pathlib.Path(env) if env else pathlib.Path.home() / ".local" / "state"


def backup_root(system: bool) -> pathlib.Path:
    if system:
        return pathlib.Path("/var/lib/diecut/backups")
    return xdg_state_home() / "diecut" / "backups"


def icon_search_dirs(include_user: bool = True) -> List[Tuple[str, pathlib.Path]]:
    dirs: List[Tuple[str, pathlib.Path]] = []
    seen: set[pathlib.Path] = set()

    def _add(scope: str, path: pathlib.Path) -> None:
        key = pathlib.Path(os.path.abspath(str(path)))
        if key not in seen:
            seen.add(key)
            dirs.append((scope, path))

    if include_user:
        _add("user", xdg_data_home() / "icons")
        _add("user", pathlib.Path.home() / ".local" / "share" / "icons")
        _add("user", pathlib.Path.home() / ".icons")

    raw_sys = os.environ.get("XDG_DATA_DIRS", "/usr/local/share:/usr/share")
    for part in raw_sys.split(":"):
        part = part.strip()
        if not part:
            continue
        p = pathlib.Path(part)
        # Treat user-home XDG_DATA_DIRS entries (e.g. flatpak exports) carefully.
        if str(p).startswith(str(pathlib.Path.home())):
            if include_user:
                _add("user", p / "icons")
        else:
            _add("system", p / "icons")
    for fallback in (pathlib.Path("/usr/local/share/icons"), pathlib.Path("/usr/share/icons")):
        _add("system", fallback)
    return dirs


def detect_distro_family() -> str:
    os_release = pathlib.Path("/etc/os-release")
    if not os_release.is_file():
        return "generic"
    vals: Dict[str, str] = {}
    for line in os_release.read_text(encoding="utf-8", errors="ignore").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            vals[k.strip()] = v.strip().strip('"').strip("'")
    tokens = f"{vals.get('ID', '')} {vals.get('ID_LIKE', '')}".lower()
    if any(t in tokens for t in ("arch", "cachyos", "manjaro", "endeavouros", "artix", "garuda")):
        return "arch"
    if any(t in tokens for t in ("debian", "ubuntu", "pop", "mint", "elementary", "zorin", "kali")):
        return "debian"
    if any(t in tokens for t in ("fedora", "rhel", "centos", "nobara", "rocky", "almalinux")):
        return "fedora"
    if any(t in tokens for t in ("suse", "opensuse", "tumbleweed", "leap")):
        return "suse"
    if "nixos" in tokens:
        return "nixos"
    if "void" in tokens:
        return "void"
    if "alpine" in tokens:
        return "alpine"
    if "gentoo" in tokens:
        return "gentoo"
    return "generic"


def pkg_hint(family: str, package: str) -> str:
    hints: Dict[Tuple[str, str], str] = {
        ("arch", "papirus"): "sudo pacman -S papirus-icon-theme",
        ("debian", "papirus"): "sudo apt install papirus-icon-theme",
        ("fedora", "papirus"): "sudo dnf install papirus-icon-theme",
        ("suse", "papirus"): "sudo zypper install papirus-icon-theme",
        ("nixos", "papirus"): "Add pkgs.papirus-icon-theme to your Nix config",
        ("void", "papirus"): "sudo xbps-install -S papirus-icon-theme",
        ("alpine", "papirus"): "sudo apk add papirus-icon-theme",
        ("gentoo", "papirus"): "sudo emerge x11-themes/papirus-icon-theme",
    }
    return hints.get((family, package), f"Install {package}-icon-theme via your package manager")


def detect_desktops() -> List[str]:
    found: List[str] = []

    def _add(tag: str) -> None:
        if tag not in found:
            found.append(tag)

    raw_xcd = os.environ.get("XDG_CURRENT_DESKTOP", "")
    raw_ds = os.environ.get("DESKTOP_SESSION", "")
    combined = f"{raw_xcd}:{raw_ds}".lower()
    for part in re.split(r"[:;/,\s]+", combined):
        if not part:
            continue
        if part in DE_PROFILES:
            _add(part)
        elif "kde" in part or "plasma" in part:
            _add("kde")
        elif "gnome" in part:
            _add("gnome")
        elif "xfce" in part:
            _add("xfce")
        elif "cinnamon" in part or "x-cinnamon" in part:
            _add("cinnamon")
        elif "mate" in part:
            _add("mate")
        elif "cosmic" in part:
            _add("cosmic")
        elif "lxqt" in part:
            _add("lxqt")
        elif "lxde" in part:
            _add("lxde")
        elif "budgie" in part:
            _add("budgie")
        elif "hyprland" in part:
            _add("hyprland")
        elif "sway" in part:
            _add("sway")
        elif "niri" in part:
            _add("niri")
        elif "river" in part:
            _add("river")

    if os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        _add("hyprland")
    if os.environ.get("SWAYSOCK"):
        _add("sway")
    if os.environ.get("NIRI_SOCKET"):
        _add("niri")
    if os.environ.get("KDE_FULL_SESSION"):
        _add("kde")
    return found


# ---------------------------------------------------------------------------
# Icon theme discovery & validation
# ---------------------------------------------------------------------------

def parse_index_theme(index_path: pathlib.Path) -> Dict[str, object]:
    name = index_path.parent.name
    comment = ""
    inherits: List[str] = []
    contexts: List[str] = []
    in_icon_theme = False
    try:
        lines = index_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return {"name": name, "comment": comment, "inherits": inherits, "contexts": contexts}

    for line in lines:
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            in_icon_theme = s == "[Icon Theme]"
            continue
        if not in_icon_theme or "=" not in s or s.startswith("#"):
            continue
        k, v = s.split("=", 1)
        k = k.strip()
        v = v.strip()
        if k == "Name" and v:
            name = v
        elif k == "Comment":
            comment = v
        elif k == "Inherits":
            inherits = [x.strip() for x in v.split(",") if x.strip()]
        elif k == "Directories":
            ctx_set = []
            for entry in v.split(","):
                entry = entry.strip()
                if not entry:
                    continue
                ctx = entry.split("/")[-1]
                if ctx and ctx not in ctx_set:
                    ctx_set.append(ctx)
            contexts = ctx_set
    return {"name": name, "comment": comment, "inherits": inherits, "contexts": contexts}


def discover_themes(include_user: bool = True, include_all: bool = False) -> Dict[str, ThemeInfo]:
    themes: Dict[str, ThemeInfo] = {}
    for scope, base in icon_search_dirs(include_user=include_user):
        if not base.is_dir():
            continue
        try:
            entries = sorted(base.iterdir(), key=lambda p: p.name.lower())
        except OSError:
            continue
        for entry in entries:
            if entry.name in themes:
                continue
            if not entry.is_dir():
                continue
            idx = entry / "index.theme"
            if not idx.is_file():
                continue
            meta = parse_index_theme(idx)
            # Skip cursor-only themes (have cursors/ and no declared icon Directories).
            if not meta["contexts"] and (entry / "cursors").is_dir():
                continue
            if not include_all and entry.name in _NON_ICON_THEMES:
                continue
            is_diecut = entry.name.startswith("diecut-") or str(meta["name"]).lower().startswith("diecut ")
            themes[entry.name] = ThemeInfo(
                name=entry.name,
                path=entry,
                scope=scope,
                display_name=str(meta["name"]),
                comment=str(meta["comment"]),
                inherits=list(meta["inherits"]),
                is_symlink=entry.is_symlink(),
                resolved_path=entry.resolve(),
                contexts=list(meta["contexts"]),
                is_diecut=is_diecut,
            )
    return themes


def validate_theme_name(name: str) -> str:
    cleaned = name.strip()
    if not cleaned or cleaned in (".", "..") or not _VALID_THEME_RE.match(cleaned) or ".." in cleaned:
        raise ValueError(f"Invalid icon theme name: {name!r}")
    return cleaned


def resolve_theme_name(
    raw_theme: Optional[str],
    variant: Optional[str],
    preset: Optional[str],
    installed: Dict[str, ThemeInfo],
) -> str:
    if raw_theme:
        t = THEME_SHORTHANDS.get(raw_theme.lower(), raw_theme)
        return validate_theme_name(t)
    if variant:
        if preset:
            candidate = f"diecut-{variant}-{preset}"
            return validate_theme_name(candidate)
        return validate_theme_name(f"diecut-{variant}")
    if preset:
        for var in ("papercraft", "arcade"):
            cand = f"diecut-{var}-{preset}"
            if cand in installed:
                return cand
        return validate_theme_name(f"diecut-papercraft-{preset}")
    raise ValueError("Specify a theme name or --variant/--preset.")


def check_inherits(theme: ThemeInfo, all_themes: Dict[str, ThemeInfo]) -> List[str]:
    missing: List[str] = []
    for parent in theme.inherits:
        if parent in _NON_ICON_THEMES:
            continue
        if parent not in all_themes:
            # Double-check user+system dirs even if theme itself is checked in system mode.
            found = any((d / parent / "index.theme").is_file() for _, d in icon_search_dirs(include_user=True))
            if not found:
                missing.append(parent)
    return missing


# ---------------------------------------------------------------------------
# Format-preserving readers & atomic writers
# ---------------------------------------------------------------------------

def resolve_writable_path(path: pathlib.Path, allow_create: bool) -> Tuple[Optional[pathlib.Path], Optional[str]]:
    """Return (actual_path_to_write, note_or_error).

    Handles symlinks cleanly: follows writable symlinks (e.g. GNU Stow dotfiles),
    but refuses read-only symlinks (e.g. NixOS /nix/store) instead of clobbering them.
    """
    if path.is_symlink():
        real = path.resolve()
        if not real.exists():
            return None, f"broken symlink ({path} -> {real})"
        if not os.access(real, os.W_OK):
            return None, f"read-only symlink ({path} -> {real}); manage declaratively"
        return real, f"via symlink -> {real}"
    if path.exists():
        if not os.access(path, os.W_OK):
            return None, f"not writable ({path})"
        return path, None
    if not allow_create:
        return None, "config not present"
    # Walk up to check whether nearest existing parent is writable.
    parent = path.parent
    while not parent.exists() and parent != parent.parent:
        parent = parent.parent
    if not os.access(parent, os.W_OK):
        return None, f"parent directory not writable ({parent})"
    return path, None


def atomic_write_text(path: pathlib.Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = 0o644
    if path.exists():
        try:
            mode = path.stat().st_mode & 0o777
        except OSError:
            pass
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        os.chmod(tmp_name, mode)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def read_ini_key(path: pathlib.Path, section: str, key: str) -> Optional[str]:
    if not path.is_file():
        return None
    header = f"[{section}]"
    in_sec = False
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            in_sec = s == header
            continue
        if in_sec and not s.startswith(("#", ";")) and "=" in line:
            lhs, rhs = line.split("=", 1)
            if lhs.strip() == key:
                return rhs.strip()
    return None


def update_ini_key(text: str, section: str, key: str, value: str) -> str:
    """Update or insert key=value inside [section], preserving comments and style."""
    lines = text.splitlines(keepends=True)
    header = f"[{section}]"
    in_sec = False
    sec_found = False
    updated = False
    out: List[str] = []
    # Preserve ` = ` spacing if existing lines in this section use it.
    sep = "="
    for line in lines:
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            if in_sec and not updated:
                if out and not out[-1].endswith("\n"):
                    out[-1] += "\n"
                out.append(f"{key}{sep}{value}\n")
                updated = True
            in_sec = s == header
            if in_sec:
                sec_found = True
            out.append(line)
            continue
        if in_sec and not s.startswith(("#", ";")) and "=" in line:
            lhs, rhs = line.split("=", 1)
            if lhs.strip() == key:
                detected_sep = " = " if lhs.endswith(" ") and rhs.startswith(" ") else "="
                out.append(f"{key}{detected_sep}{value}\n")
                updated = True
                continue
            if lhs.endswith(" ") and rhs.startswith(" "):
                sep = " = "
        out.append(line)
    if in_sec and not updated:
        if out and not out[-1].endswith("\n"):
            out[-1] += "\n"
        out.append(f"{key}{sep}{value}\n")
        updated = True
    if not sec_found:
        if out and not out[-1].endswith("\n"):
            out[-1] += "\n"
        if out and out[-1].strip() != "":
            out.append("\n")
        out.append(f"{header}\n{key}{sep}{value}\n")
    return "".join(out)


_GTK2_RE = re.compile(r'^(\s*gtk-icon-theme-name\s*=\s*)(.+?)\s*$')


def gtk2_rc_path() -> pathlib.Path:
    env = os.environ.get("GTK2_RC_FILES", "")
    if env:
        first = env.split(":")[0].strip()
        if first:
            return pathlib.Path(first).expanduser()
    return pathlib.Path.home() / ".gtkrc-2.0"


def read_gtk2_key(path: pathlib.Path) -> Optional[str]:
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.lstrip().startswith("#"):
            continue
        m = _GTK2_RE.match(line)
        if m:
            return m.group(2).strip().strip('"').strip("'")
    return None


def update_gtk2_key(text: str, value: str) -> str:
    lines = text.splitlines(keepends=True)
    updated = False
    out: List[str] = []
    for line in lines:
        if not line.lstrip().startswith("#") and _GTK2_RE.match(line.rstrip("\r\n")):
            out.append(f'gtk-icon-theme-name="{value}"\n')
            updated = True
        else:
            out.append(line)
    if not updated:
        if out and not out[-1].endswith("\n"):
            out[-1] += "\n"
        out.append(f'gtk-icon-theme-name="{value}"\n')
    return "".join(out)


_XSD_RE = re.compile(r'^(\s*Net/IconThemeName\s+)(.+?)\s*$')


def read_xsettingsd_key(path: pathlib.Path) -> Optional[str]:
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.lstrip().startswith("#"):
            continue
        m = _XSD_RE.match(line)
        if m:
            return m.group(2).strip().strip('"')
    return None


def update_xsettingsd_key(text: str, value: str) -> str:
    lines = text.splitlines(keepends=True)
    updated = False
    out: List[str] = []
    for line in lines:
        if not line.lstrip().startswith("#") and _XSD_RE.match(line.rstrip("\r\n")):
            out.append(f'Net/IconThemeName "{value}"\n')
            updated = True
        else:
            out.append(line)
    if not updated:
        if out and not out[-1].endswith("\n"):
            out[-1] += "\n"
        out.append(f'Net/IconThemeName "{value}"\n')
    return "".join(out)


def read_cosmic_value(path: pathlib.Path) -> Optional[str]:
    if not path.is_file():
        return None
    raw = path.read_text(encoding="utf-8", errors="ignore").strip()
    if len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"':
        return raw[1:-1]
    return raw or None


def cosmic_files(include_bundles: bool = False) -> List[pathlib.Path]:
    root = xdg_config_home() / "cosmic"
    if not root.is_dir():
        return []
    files: List[pathlib.Path] = []
    for dname in COSMIC_ACTIVE_DIRS:
        p = root / dname / "v2" / "icon_theme"
        if p.exists() or p.is_symlink():
            files.append(p)
    if include_bundles:
        for p in sorted(root.glob("com.system76.CosmicThemeBundle.*/v2/icon_theme")):
            if p not in files:
                files.append(p)
    return files


# ---------------------------------------------------------------------------
# Daemon command helpers (gsettings, xfconf-query, flatpak, dconf)
# ---------------------------------------------------------------------------

def _run(cmd: Sequence[str], timeout: int = 8) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)


def gsettings_available(schema: str, key: str) -> Tuple[bool, bool, str]:
    """Return (schema_has_key, is_writable, reason)."""
    if not shutil.which("gsettings"):
        return False, False, "gsettings not installed"
    try:
        chk = _run(["gsettings", "writable", schema, key])
    except (OSError, subprocess.SubprocessError) as exc:
        return False, False, str(exc)
    if chk.returncode != 0:
        err = (chk.stderr or chk.stdout).strip() or "schema unavailable"
        return False, False, err
    writable = chk.stdout.strip().lower() == "true"
    return True, writable, "" if writable else "key not writable (locked by policy/dconf)"


def gsettings_get(schema: str, key: str) -> Optional[str]:
    ok, _, _ = gsettings_available(schema, key)
    if not ok:
        return None
    try:
        res = _run(["gsettings", "get", schema, key])
    except (OSError, subprocess.SubprocessError):
        return None
    if res.returncode != 0:
        return None
    val = res.stdout.strip()
    if len(val) >= 2 and val[0] in ("'", '"') and val[-1] == val[0]:
        return val[1:-1]
    return val


def xfconf_get() -> Tuple[bool, Optional[str], str]:
    if not shutil.which("xfconf-query"):
        return False, None, "xfconf-query not installed"
    try:
        res = _run(["xfconf-query", "-c", "xsettings", "-p", "/Net/IconThemeName"])
    except (OSError, subprocess.SubprocessError) as exc:
        return False, None, str(exc)
    if res.returncode != 0:
        err = (res.stderr or res.stdout).strip() or "xfconf channel unavailable"
        return False, None, err
    return True, res.stdout.strip(), ""


def flatpak_overrides_path() -> pathlib.Path:
    return xdg_data_home() / "flatpak" / "overrides" / "global"


def flatpak_has_icons_access(required_dir: Optional[pathlib.Path] = None) -> Tuple[bool, str]:
    if not shutil.which("flatpak"):
        return False, "flatpak not installed"
    try:
        res = _run(["flatpak", "override", "--user", "--show"])
    except (OSError, subprocess.SubprocessError) as exc:
        return False, str(exc)
    if res.returncode != 0:
        return False, (res.stderr or "failed to query flatpak overrides").strip()
    fs_entries: List[str] = []
    for line in res.stdout.splitlines():
        if line.startswith("filesystems="):
            fs_entries.extend(x for x in line.split("=", 1)[1].split(";") if x)
    need_xdg = "xdg-data/icons:ro" in fs_entries or "xdg-data/icons" in fs_entries
    need_dot_icons = False
    if required_dir and str(required_dir).startswith(str(pathlib.Path.home() / ".icons")):
        need_dot_icons = "~/.icons:ro" in fs_entries or "~/.icons" in fs_entries
        return need_dot_icons, ("ok" if need_dot_icons else "missing ~/.icons:ro")
    if need_xdg:
        return True, "xdg-data/icons:ro"
    return False, "missing xdg-data/icons:ro"


# ---------------------------------------------------------------------------
# Backup & restore
# ---------------------------------------------------------------------------

def save_backup(
    system: bool,
    theme: str,
    file_entries: List[Tuple[pathlib.Path, bool]],
    gsettings_entries: List[Tuple[str, str, Optional[str]]],
    xfconf_entries: List[Tuple[str, str, Optional[str]]],
) -> Optional[pathlib.Path]:
    if not file_entries and not gsettings_entries and not xfconf_entries:
        return None
    root = backup_root(system)
    root.mkdir(parents=True, exist_ok=True)
    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    snap_dir = root / stamp
    suffix = 1
    while snap_dir.exists():
        suffix += 1
        snap_dir = root / f"{stamp}-{suffix}"
    files_dir = snap_dir / "files"
    files_dir.mkdir(parents=True, exist_ok=True)

    manifest_entries: List[Dict[str, object]] = []
    for idx, (orig_path, existed) in enumerate(file_entries):
        entry: Dict[str, object] = {
            "kind": "file",
            "path": str(orig_path),
            "existed": existed,
        }
        if existed and orig_path.is_file():
            rel = f"files/{idx}_{orig_path.name}"
            dst = snap_dir / rel
            dst.write_bytes(orig_path.read_bytes())
            entry["backup_rel"] = rel
        manifest_entries.append(entry)

    for schema, key, prev in gsettings_entries:
        manifest_entries.append({
            "kind": "gsettings",
            "schema": schema,
            "key": key,
            "value": prev,
        })

    for channel, prop, prev in xfconf_entries:
        manifest_entries.append({
            "kind": "xfconf",
            "channel": channel,
            "prop": prop,
            "value": prev,
        })

    manifest = {
        "id": snap_dir.name,
        "created_at": _dt.datetime.now().isoformat(timespec="seconds"),
        "scope": "system" if system else "user",
        "theme": theme,
        "entries": manifest_entries,
    }
    atomic_write_text(snap_dir / "manifest.json", json.dumps(manifest, indent=2) + "\n")

    latest = root / "latest"
    try:
        if latest.is_symlink() or latest.exists():
            latest.unlink()
        latest.symlink_to(snap_dir.name)
    except OSError:
        pass

    # Prune oldest snapshots beyond MAX_BACKUPS.
    snaps = sorted(
        (p for p in root.iterdir() if p.is_dir() and (p / "manifest.json").is_file()),
        key=lambda p: p.name,
    )
    while len(snaps) > MAX_BACKUPS:
        old = snaps.pop(0)
        shutil.rmtree(old, ignore_errors=True)

    return snap_dir


def list_backups(system: bool) -> List[Dict[str, object]]:
    root = backup_root(system)
    if not root.is_dir():
        return []
    out: List[Dict[str, object]] = []
    for p in sorted(root.iterdir(), key=lambda x: x.name, reverse=True):
        mf = p / "manifest.json"
        if p.is_dir() and mf.is_file():
            try:
                data = json.loads(mf.read_text(encoding="utf-8"))
                out.append(data)
            except (OSError, json.JSONDecodeError):
                continue
    return out


def restore_backup(
    backup_id: str,
    system: bool,
    dry_run: bool,
    no_refresh: bool,
) -> Tuple[int, List[TargetResult]]:
    if system and not dry_run and os.geteuid() != 0:
        raise PermissionError("System restore requires root. Re-run with sudo.")
    root = backup_root(system)
    if backup_id == "latest":
        latest = root / "latest"
        if latest.is_symlink():
            snap_dir = (root / os.readlink(latest)).resolve()
        else:
            snaps = list_backups(system)
            if not snaps:
                raise FileNotFoundError(f"No backups found in {root}")
            snap_dir = root / str(snaps[0]["id"])
    else:
        validate_theme_name(backup_id)
        snap_dir = (root / backup_id).resolve()
        if snap_dir.parent != root.resolve():
            raise ValueError(f"Invalid backup ID: {backup_id!r}")
    mf = snap_dir / "manifest.json"
    if not mf.is_file():
        raise FileNotFoundError(f"Backup not found: {snap_dir}")

    data = json.loads(mf.read_text(encoding="utf-8"))
    results: List[TargetResult] = []
    touched_xsd = False
    touched_kde = False
    touched_dconf = False

    for entry in data.get("entries", []):
        kind = entry.get("kind")
        if kind == "file":
            dest = pathlib.Path(str(entry["path"]))
            existed = bool(entry.get("existed"))
            if existed:
                src = snap_dir / str(entry["backup_rel"])
                if not src.is_file():
                    results.append(TargetResult(str(dest), "file", "failed", f"missing snapshot file {src}"))
                    continue
                if dry_run:
                    results.append(TargetResult(str(dest), "file", "planned", f"restore from {src.name}"))
                else:
                    atomic_write_text(dest, src.read_text(encoding="utf-8"))
                    results.append(TargetResult(str(dest), "file", "updated", "restored"))
            else:
                if dest.exists():
                    if dry_run:
                        results.append(TargetResult(str(dest), "file", "planned", "remove newly created file"))
                    else:
                        dest.unlink()
                        results.append(TargetResult(str(dest), "file", "updated", "removed (did not exist before)"))
                else:
                    results.append(TargetResult(str(dest), "file", "unchanged", "already absent"))
            if dest.name == "xsettingsd.conf":
                touched_xsd = True
            elif dest.name == "kdeglobals":
                touched_kde = True
            elif str(dest).startswith("/etc/dconf/"):
                touched_dconf = True

        elif kind == "gsettings":
            schema = str(entry["schema"])
            key = str(entry["key"])
            val = entry.get("value")
            if val is None:
                results.append(TargetResult(f"{schema}.{key}", "gsettings", "skipped", "no previous value recorded"))
                continue
            if dry_run:
                results.append(TargetResult(f"{schema}.{key}", "gsettings", "planned", f"set -> {val!r}"))
            else:
                ok, writable, reason = gsettings_available(schema, key)
                if not ok or not writable:
                    results.append(TargetResult(f"{schema}.{key}", "gsettings", "failed", reason))
                    continue
                res = _run(["gsettings", "set", schema, key, str(val)])
                if res.returncode == 0:
                    results.append(TargetResult(f"{schema}.{key}", "gsettings", "updated", f"restored -> {val}"))
                else:
                    results.append(TargetResult(f"{schema}.{key}", "gsettings", "failed", res.stderr.strip()))

        elif kind == "xfconf":
            channel = str(entry["channel"])
            prop = str(entry["prop"])
            val = entry.get("value")
            if val is None:
                results.append(TargetResult(f"xfconf:{prop}", "xfconf", "skipped", "no previous value recorded"))
                continue
            if dry_run:
                results.append(TargetResult(f"xfconf:{prop}", "xfconf", "planned", f"set -> {val!r}"))
            else:
                res = _run(["xfconf-query", "-c", channel, "-p", prop, "-s", str(val)])
                if res.returncode == 0:
                    results.append(TargetResult(f"xfconf:{prop}", "xfconf", "updated", f"restored -> {val}"))
                else:
                    results.append(TargetResult(f"xfconf:{prop}", "xfconf", "failed", res.stderr.strip()))

    if not dry_run and not no_refresh:
        refresh_caches_and_daemons(None, touched_xsd, touched_kde, touched_dconf, dry_run=False)

    rc = 1 if any(r.status == "failed" for r in results) else 0
    return rc, results


# ---------------------------------------------------------------------------
# Target resolution
# ---------------------------------------------------------------------------

def parse_target_list(values: Optional[Sequence[str]]) -> List[str]:
    out: List[str] = []
    if not values:
        return out
    for raw in values:
        for item in raw.split(","):
            name = item.strip().lower()
            if not name:
                continue
            if name == "all":
                for t in USER_TARGETS:
                    if t not in out:
                        out.append(t)
                continue
            if name not in ALL_TARGETS:
                raise ValueError(
                    f"Unknown target {name!r}. Valid: {', '.join(ALL_TARGETS)}, all"
                )
            if name not in out:
                out.append(name)
    return out


def resolve_targets(
    only: Optional[Sequence[str]],
    exclude: Optional[Sequence[str]],
    de: Optional[str],
    include_flatpak: bool,
) -> List[str]:
    if only:
        targets = parse_target_list(only)
    elif de:
        de_key = de.strip().lower()
        if de_key == "auto":
            detected = detect_desktops()
            targets = []
            for d in detected:
                for t in DE_PROFILES.get(d, ()):
                    if t not in targets:
                        targets.append(t)
            if not targets:
                targets = list(USER_TARGETS)
        elif de_key == "all":
            targets = list(USER_TARGETS)
        elif de_key in DE_PROFILES:
            targets = list(DE_PROFILES[de_key])
        else:
            valid = ", ".join(["auto", "all", *sorted(DE_PROFILES.keys())])
            raise ValueError(f"Unknown DE profile {de!r}. Valid: {valid}")
    else:
        targets = list(USER_TARGETS)

    if include_flatpak and "flatpak" not in targets:
        targets.append("flatpak")

    excluded = set(parse_target_list(exclude))
    return [t for t in targets if t not in excluded]


# ---------------------------------------------------------------------------
# Status inspection
# ---------------------------------------------------------------------------

def inspect_status(targets: Sequence[str], system: bool) -> List[Dict[str, Optional[str]]]:
    rows: List[Dict[str, Optional[str]]] = []
    cfg = xdg_config_home()
    all_themes = discover_themes(include_user=not system, include_all=True)

    def _add(target: str, source: str, value: Optional[str], note: str = "") -> None:
        exists_note = ""
        if value:
            exists_note = "ok" if value in all_themes else "missing"
        rows.append({
            "target": target,
            "source": source,
            "theme": value,
            "installed": exists_note,
            "note": note,
        })

    if system:
        for t, p, sec, key in (
            ("gtk3", pathlib.Path("/etc/gtk-3.0/settings.ini"), "Settings", "gtk-icon-theme-name"),
            ("gtk4", pathlib.Path("/etc/gtk-4.0/settings.ini"), "Settings", "gtk-icon-theme-name"),
            ("kde", pathlib.Path("/etc/xdg/kdeglobals"), "Icons", "Theme"),
        ):
            val = read_ini_key(p, sec, key)
            _add(t, str(p), val, "" if p.is_file() else "absent")
        dconf_f = pathlib.Path("/etc/dconf/db/local.d/00-diecut-icons")
        val = read_ini_key(dconf_f, "org/gnome/desktop/interface", "icon-theme")
        if val:
            val = val.strip("'\"")
        _add("dconf", str(dconf_f), val, "" if dconf_f.is_file() else "absent")
        return rows

    for t in targets:
        if t in ("gnome", "cinnamon", "mate"):
            schema = {
                "gnome": "org.gnome.desktop.interface",
                "cinnamon": "org.cinnamon.desktop.interface",
                "mate": "org.mate.interface",
            }[t]
            ok, writable, reason = gsettings_available(schema, "icon-theme")
            if ok:
                val = gsettings_get(schema, "icon-theme")
                _add(t, f"gsettings:{schema}", val, "" if writable else reason)
            else:
                _add(t, f"gsettings:{schema}", None, reason)
        elif t == "gtk2":
            p = gtk2_rc_path()
            _add(t, str(p), read_gtk2_key(p), "" if p.is_file() else "absent")
        elif t == "gtk3":
            p = cfg / "gtk-3.0" / "settings.ini"
            _add(t, str(p), read_ini_key(p, "Settings", "gtk-icon-theme-name"), "" if p.is_file() else "absent")
        elif t == "gtk4":
            p = cfg / "gtk-4.0" / "settings.ini"
            _add(t, str(p), read_ini_key(p, "Settings", "gtk-icon-theme-name"), "" if p.is_file() else "absent")
        elif t == "kde":
            p = cfg / "kdeglobals"
            _add(t, str(p), read_ini_key(p, "Icons", "Theme"), "" if p.is_file() else "absent")
        elif t == "qt5":
            p = cfg / "qt5ct" / "qt5ct.conf"
            _add(t, str(p), read_ini_key(p, "Appearance", "icon_theme"), "" if p.is_file() else "absent")
        elif t == "qt6":
            p = cfg / "qt6ct" / "qt6ct.conf"
            _add(t, str(p), read_ini_key(p, "Appearance", "icon_theme"), "" if p.is_file() else "absent")
        elif t == "cosmic":
            files = cosmic_files(include_bundles=False)
            if not files:
                _add(t, str(cfg / "cosmic"), None, "absent")
            else:
                for p in files:
                    _add(t, str(p), read_cosmic_value(p))
        elif t == "xfce":
            ok, val, reason = xfconf_get()
            _add(t, "xfconf:xsettings:/Net/IconThemeName", val if ok else None, reason)
        elif t == "lxqt":
            p = cfg / "lxqt" / "lxqt.conf"
            _add(t, str(p), read_ini_key(p, "General", "icon_theme"), "" if p.is_file() else "absent")
        elif t == "lxde":
            p1 = cfg / "lxsession" / "LXDE" / "desktop.conf"
            p2 = cfg / "libfm" / "libfm.conf"
            _add(t, str(p1), read_ini_key(p1, "GTK", "sNet/IconThemeName"), "" if p1.is_file() else "absent")
            _add(t, str(p2), read_ini_key(p2, "config", "icon_theme"), "" if p2.is_file() else "absent")
        elif t == "xsettingsd":
            p = cfg / "xsettingsd" / "xsettingsd.conf"
            _add(t, str(p), read_xsettingsd_key(p), "" if p.is_file() else "absent")
        elif t == "flatpak":
            ok, msg = flatpak_has_icons_access()
            _add(t, "flatpak:user-overrides", "ok" if ok else None, msg)
    return rows


# ---------------------------------------------------------------------------
# Cache refresh & live desktop reload
# ---------------------------------------------------------------------------

def refresh_caches_and_daemons(
    theme_dir: Optional[pathlib.Path],
    touched_xsd: bool,
    touched_kde: bool,
    touched_dconf: bool,
    dry_run: bool,
) -> List[str]:
    actions: List[str] = []

    if theme_dir is not None and theme_dir.is_dir():
        if os.access(theme_dir, os.W_OK):
            for cache_bin in ("gtk-update-icon-cache", "gtk4-update-icon-cache"):
                if shutil.which(cache_bin):
                    actions.append(f"{cache_bin} -q -f -t {theme_dir}")
                    if not dry_run:
                        try:
                            _run([cache_bin, "-q", "-f", "-t", str(theme_dir)], timeout=30)
                        except (OSError, subprocess.SubprocessError):
                            pass

    if touched_dconf and shutil.which("dconf"):
        actions.append("dconf update")
        if not dry_run:
            try:
                _run(["dconf", "update"], timeout=15)
            except (OSError, subprocess.SubprocessError):
                pass

    if touched_xsd and shutil.which("pkill"):
        # Only signal if xsettingsd is actually running.
        try:
            chk = _run(["pkill", "-0", "-x", "xsettingsd"])
            if chk.returncode == 0:
                actions.append("pkill -HUP -x xsettingsd")
                if not dry_run:
                    _run(["pkill", "-HUP", "-x", "xsettingsd"])
        except (OSError, subprocess.SubprocessError):
            pass

    if touched_kde and os.environ.get("KDE_FULL_SESSION"):
        if shutil.which("dbus-send"):
            cmd = [
                "dbus-send",
                "--type=signal",
                "/KIconLoader",
                "org.kde.KIconLoader.iconChanged",
                "int32:0",
            ]
            actions.append(" ".join(cmd))
            if not dry_run:
                try:
                    _run(cmd, timeout=5)
                except (OSError, subprocess.SubprocessError):
                    pass

    return actions


# ---------------------------------------------------------------------------
# Apply theme (user or system-wide)
# ---------------------------------------------------------------------------

def apply_theme(
    theme: str,
    targets: Sequence[str],
    *,
    system: bool = False,
    create: bool = False,
    cosmic_bundles: bool = False,
    force: bool = False,
    dry_run: bool = False,
    no_backup: bool = False,
    no_refresh: bool = False,
) -> Tuple[int, List[TargetResult], Optional[pathlib.Path], List[str], List[str]]:
    warnings: List[str] = []
    results: List[TargetResult] = []
    family = detect_distro_family()

    all_themes = discover_themes(include_user=True, include_all=True)
    scope_themes = discover_themes(include_user=not system, include_all=True)
    theme_info = scope_themes.get(theme)

    if theme_info is None:
        if system and theme in all_themes:
            msg = (
                f"Theme {theme!r} is only installed for your user ({all_themes[theme].path}), "
                f"not in /usr/share/icons or /usr/local/share/icons."
            )
            if not force:
                raise SystemExit(
                    f"Error: {msg}\nInstall it system-wide first (e.g. "
                    f"sudo ./install.sh --yes --copy --install-dir /usr/share/icons) or pass --force."
                )
            warnings.append(msg)
        else:
            msg = f"Theme {theme!r} not found in {'system' if system else 'XDG'} icon directories."
            if not force:
                diecut_names = sorted(k for k, v in scope_themes.items() if v.is_diecut)
                hint = f"\nInstalled diecut themes: {', '.join(diecut_names)}" if diecut_names else ""
                raise SystemExit(f"Error: {msg}{hint}\nUse './switch_theme.py list' or pass --force.")
            warnings.append(msg)
    else:
        missing_parents = check_inherits(theme_info, all_themes)
        for parent in missing_parents:
            hint = f" ({pkg_hint(family, 'papirus')})" if "papirus" in parent.lower() else ""
            warnings.append(f"Inherited fallback theme {parent!r} is not installed{hint}.")

    if system and not dry_run and os.geteuid() != 0:
        raise PermissionError(
            "System-wide mode (--system) writes to /etc and requires root. "
            f"Re-run with: sudo {sys.argv[0]} set {theme} --system"
        )

    backup_files: List[Tuple[pathlib.Path, bool]] = []
    backup_gsettings: List[Tuple[str, str, Optional[str]]] = []
    backup_xfconf: List[Tuple[str, str, Optional[str]]] = []
    pending_writes: List[Tuple[pathlib.Path, pathlib.Path, str, str, str]] = []  # (actual, raw_path, target, old_text, new_text)
    pending_gsettings: List[Tuple[str, str, str, Optional[str]]] = []
    pending_xfconf: List[Tuple[str, str, str, Optional[str]]] = []
    pending_flatpak: List[List[str]] = []

    touched_xsd = False
    touched_kde = False
    touched_dconf = False

    def _queue_file(
        target: str,
        raw_path: pathlib.Path,
        old_val: Optional[str],
        updater,
        allow_create: bool,
    ) -> None:
        nonlocal touched_xsd, touched_kde, touched_dconf
        actual, note = resolve_writable_path(raw_path, allow_create=allow_create)
        if actual is None:
            if system and not dry_run:
                results.append(TargetResult(target, str(raw_path), "failed", note or "unwritable"))
            elif system and dry_run and not raw_path.exists():
                old_text = ""
                new_text = updater(old_text)
                results.append(TargetResult(target, str(raw_path), "planned", f"create -> {theme}", old_val, theme))
            elif system and dry_run:
                old_text = raw_path.read_text(encoding="utf-8", errors="ignore")
                new_text = updater(old_text)
                if new_text == old_text:
                    results.append(TargetResult(target, str(raw_path), "unchanged", f"already {theme}", old_val, theme))
                else:
                    results.append(TargetResult(target, str(raw_path), "planned", f"{old_val or '<unset>'} -> {theme}", old_val, theme))
            else:
                results.append(TargetResult(target, str(raw_path), "skipped", note or "skipped"))
            return
        existed = actual.is_file()
        old_text = actual.read_text(encoding="utf-8", errors="ignore") if existed else ""
        new_text = updater(old_text)
        if new_text == old_text:
            results.append(TargetResult(target, str(raw_path), "unchanged", f"already {theme}", old_val, theme))
            return
        if raw_path.name == "xsettingsd.conf":
            touched_xsd = True
        elif raw_path.name == "kdeglobals":
            touched_kde = True
        elif str(raw_path).startswith("/etc/dconf/"):
            touched_dconf = True
        backup_files.append((actual, existed))
        suffix = f" ({note})" if note else ""
        pending_writes.append((actual, raw_path, target, old_text, new_text))
        status = "planned" if dry_run else "updated"
        action = "create" if not existed else f"{old_val or '<unset>'} -> {theme}"
        results.append(TargetResult(target, str(raw_path), status, f"{action}{suffix}", old_val, theme))

    if system:
        _queue_file(
            "gtk3",
            pathlib.Path("/etc/gtk-3.0/settings.ini"),
            read_ini_key(pathlib.Path("/etc/gtk-3.0/settings.ini"), "Settings", "gtk-icon-theme-name"),
            lambda t: update_ini_key(t, "Settings", "gtk-icon-theme-name", theme),
            allow_create=True,
        )
        _queue_file(
            "gtk4",
            pathlib.Path("/etc/gtk-4.0/settings.ini"),
            read_ini_key(pathlib.Path("/etc/gtk-4.0/settings.ini"), "Settings", "gtk-icon-theme-name"),
            lambda t: update_ini_key(t, "Settings", "gtk-icon-theme-name", theme),
            allow_create=True,
        )
        _queue_file(
            "kde",
            pathlib.Path("/etc/xdg/kdeglobals"),
            read_ini_key(pathlib.Path("/etc/xdg/kdeglobals"), "Icons", "Theme"),
            lambda t: update_ini_key(t, "Icons", "Theme", theme),
            allow_create=True,
        )
        dconf_path = pathlib.Path("/etc/dconf/db/local.d/00-diecut-icons")
        old_dconf = read_ini_key(dconf_path, "org/gnome/desktop/interface", "icon-theme")
        _queue_file(
            "dconf",
            dconf_path,
            old_dconf.strip("'\"") if old_dconf else None,
            lambda t: update_ini_key(t, "org/gnome/desktop/interface", "icon-theme", f"'{theme}'"),
            allow_create=True,
        )
        prof = pathlib.Path("/etc/dconf/profile/user")
        if not prof.is_file() or "system-db:local" not in prof.read_text(encoding="utf-8", errors="ignore"):
            warnings.append(
                "Note: /etc/dconf/profile/user does not reference 'system-db:local'. "
                "Add 'user-db:user' and 'system-db:local' to enable system-wide GNOME defaults."
            )
    else:
        cfg = xdg_config_home()
        for t in targets:
            if t in ("gnome", "cinnamon", "mate"):
                schema = {
                    "gnome": "org.gnome.desktop.interface",
                    "cinnamon": "org.cinnamon.desktop.interface",
                    "mate": "org.mate.interface",
                }[t]
                ok, writable, reason = gsettings_available(schema, "icon-theme")
                if not ok or not writable:
                    results.append(TargetResult(t, f"gsettings:{schema}", "skipped", reason))
                    continue
                prev = gsettings_get(schema, "icon-theme")
                if prev == theme:
                    results.append(TargetResult(t, f"gsettings:{schema}", "unchanged", f"already {theme}", prev, theme))
                else:
                    backup_gsettings.append((schema, "icon-theme", prev))
                    pending_gsettings.append((t, schema, "icon-theme", prev))
                    results.append(TargetResult(
                        t, f"gsettings:{schema}",
                        "planned" if dry_run else "updated",
                        f"{prev or '<unset>'} -> {theme}", prev, theme,
                    ))

            elif t == "gtk2":
                p = gtk2_rc_path()
                _queue_file(t, p, read_gtk2_key(p), lambda s: update_gtk2_key(s, theme), allow_create=create)

            elif t == "gtk3":
                p = cfg / "gtk-3.0" / "settings.ini"
                _queue_file(
                    t, p,
                    read_ini_key(p, "Settings", "gtk-icon-theme-name"),
                    lambda s: update_ini_key(s, "Settings", "gtk-icon-theme-name", theme),
                    allow_create=create,
                )

            elif t == "gtk4":
                p = cfg / "gtk-4.0" / "settings.ini"
                _queue_file(
                    t, p,
                    read_ini_key(p, "Settings", "gtk-icon-theme-name"),
                    lambda s: update_ini_key(s, "Settings", "gtk-icon-theme-name", theme),
                    allow_create=create,
                )

            elif t == "kde":
                p = cfg / "kdeglobals"
                _queue_file(
                    t, p,
                    read_ini_key(p, "Icons", "Theme"),
                    lambda s: update_ini_key(s, "Icons", "Theme", theme),
                    allow_create=create,
                )

            elif t == "qt5":
                p = cfg / "qt5ct" / "qt5ct.conf"
                _queue_file(
                    t, p,
                    read_ini_key(p, "Appearance", "icon_theme"),
                    lambda s: update_ini_key(s, "Appearance", "icon_theme", theme),
                    allow_create=create,
                )

            elif t == "qt6":
                p = cfg / "qt6ct" / "qt6ct.conf"
                _queue_file(
                    t, p,
                    read_ini_key(p, "Appearance", "icon_theme"),
                    lambda s: update_ini_key(s, "Appearance", "icon_theme", theme),
                    allow_create=create,
                )

            elif t == "cosmic":
                files = cosmic_files(include_bundles=cosmic_bundles)
                if not files and create:
                    cosmic_root = cfg / "cosmic"
                    files = [
                        cosmic_root / "com.system76.CosmicTheme.Dark" / "v2" / "icon_theme",
                        cosmic_root / "com.system76.CosmicTheme.Dark.Builder" / "v2" / "icon_theme",
                    ]
                if not files:
                    results.append(TargetResult(t, str(cfg / "cosmic"), "skipped", "config not present"))
                for p in files:
                    _queue_file(
                        t, p,
                        read_cosmic_value(p),
                        lambda _s, th=theme: f'"{th}"\n',
                        allow_create=create,
                    )

            elif t == "xfce":
                ok, prev, reason = xfconf_get()
                if not ok:
                    results.append(TargetResult(t, "xfconf:xsettings:/Net/IconThemeName", "skipped", reason))
                elif prev == theme:
                    results.append(TargetResult(
                        t, "xfconf:xsettings:/Net/IconThemeName", "unchanged", f"already {theme}", prev, theme,
                    ))
                else:
                    backup_xfconf.append(("xsettings", "/Net/IconThemeName", prev))
                    pending_xfconf.append((t, "xsettings", "/Net/IconThemeName", prev))
                    results.append(TargetResult(
                        t, "xfconf:xsettings:/Net/IconThemeName",
                        "planned" if dry_run else "updated",
                        f"{prev or '<unset>'} -> {theme}", prev, theme,
                    ))

            elif t == "lxqt":
                p = cfg / "lxqt" / "lxqt.conf"
                _queue_file(
                    t, p,
                    read_ini_key(p, "General", "icon_theme"),
                    lambda s: update_ini_key(s, "General", "icon_theme", theme),
                    allow_create=create,
                )

            elif t == "lxde":
                p1 = cfg / "lxsession" / "LXDE" / "desktop.conf"
                p2 = cfg / "libfm" / "libfm.conf"
                _queue_file(
                    t, p1,
                    read_ini_key(p1, "GTK", "sNet/IconThemeName"),
                    lambda s: update_ini_key(s, "GTK", "sNet/IconThemeName", theme),
                    allow_create=create,
                )
                _queue_file(
                    t, p2,
                    read_ini_key(p2, "config", "icon_theme"),
                    lambda s: update_ini_key(s, "config", "icon_theme", theme),
                    allow_create=create,
                )

            elif t == "xsettingsd":
                p = cfg / "xsettingsd" / "xsettingsd.conf"
                _queue_file(
                    t, p,
                    read_xsettingsd_key(p),
                    lambda s: update_xsettingsd_key(s, theme),
                    allow_create=create,
                )

            elif t == "flatpak":
                if not shutil.which("flatpak"):
                    results.append(TargetResult(t, "flatpak", "skipped", "flatpak not installed"))
                elif theme_info is not None and theme_info.scope == "system":
                    results.append(TargetResult(t, "flatpak:user-overrides", "unchanged", "system theme already visible to Flatpak"))
                else:
                    req_dir = theme_info.path if theme_info else None
                    ok, msg = flatpak_has_icons_access(req_dir)
                    if ok:
                        results.append(TargetResult(t, "flatpak:user-overrides", "unchanged", f"already has {msg}"))
                    else:
                        fs_flag = "xdg-data/icons:ro"
                        if req_dir and str(req_dir).startswith(str(pathlib.Path.home() / ".icons")):
                            fs_flag = "~/.icons:ro"
                        ov = flatpak_overrides_path()
                        backup_files.append((ov, ov.is_file()))
                        pending_flatpak.append(["flatpak", "override", "--user", f"--filesystem={fs_flag}"])
                        results.append(TargetResult(
                            t, "flatpak:user-overrides",
                            "planned" if dry_run else "updated",
                            f"grant --filesystem={fs_flag}",
                        ))

    snap_dir: Optional[pathlib.Path] = None
    has_changes = bool(pending_writes or pending_gsettings or pending_xfconf or pending_flatpak)
    if not dry_run and has_changes and not no_backup:
        snap_dir = save_backup(system, theme, backup_files, backup_gsettings, backup_xfconf)

    if not dry_run:
        for actual, raw_path, target, _old_text, new_text in pending_writes:
            try:
                atomic_write_text(actual, new_text)
            except OSError as exc:
                for r in results:
                    if r.target == target and r.status == "updated" and r.kind == str(raw_path):
                        r.status = "failed"
                        r.detail = str(exc)

        for t, schema, key, _prev in pending_gsettings:
            res = _run(["gsettings", "set", schema, key, theme])
            if res.returncode != 0:
                for r in results:
                    if r.target == t and r.status == "updated":
                        r.status = "failed"
                        r.detail = (res.stderr or res.stdout).strip()

        for t, channel, prop, _prev in pending_xfconf:
            res = _run(["xfconf-query", "-c", channel, "-p", prop, "-s", theme])
            if res.returncode != 0:
                for r in results:
                    if r.target == t and r.status == "updated":
                        r.status = "failed"
                        r.detail = (res.stderr or res.stdout).strip()

        for cmd in pending_flatpak:
            res = _run(cmd, timeout=15)
            if res.returncode != 0:
                for r in results:
                    if r.target == "flatpak" and r.status == "updated":
                        r.status = "failed"
                        r.detail = (res.stderr or res.stdout).strip()

    refresh_actions: List[str] = []
    if not no_refresh and has_changes:
        refresh_actions = refresh_caches_and_daemons(
            theme_info.path if theme_info else None,
            touched_xsd,
            touched_kde,
            touched_dconf,
            dry_run=dry_run,
        )

    rc = 1 if any(r.status == "failed" for r in results) else 0
    return rc, results, snap_dir, refresh_actions, warnings


# ---------------------------------------------------------------------------
# Output helpers & interactive wizard
# ---------------------------------------------------------------------------

def print_results(
    theme: str,
    results: Sequence[TargetResult],
    snap_dir: Optional[pathlib.Path],
    refresh_actions: Sequence[str],
    warnings: Sequence[str],
    dry_run: bool,
    as_json: bool,
) -> None:
    if as_json:
        payload = {
            "theme": theme,
            "dry_run": dry_run,
            "backup": str(snap_dir) if snap_dir else None,
            "refresh_actions": list(refresh_actions),
            "warnings": list(warnings),
            "results": [r.__dict__ for r in results],
        }
        print(json.dumps(payload, indent=2))
        return

    tag = "[dry-run] " if dry_run else ""
    print(f"{tag}Target theme: {theme}")
    for r in results:
        print(f"  {r.status:<9} {r.target:<11} {r.detail}  [{r.kind}]")
    if refresh_actions:
        print(f"{tag}Refresh:")
        for a in refresh_actions:
            print(f"  - {a}")
    if snap_dir:
        print(f"Backup saved: {snap_dir}  (undo: ./switch_theme.py restore latest)")
    for w in warnings:
        print(f"[warn] {w}", file=sys.stderr)
    if not dry_run and any(r.status == "updated" for r in results):
        print("Reopen running GTK/Qt/Electron/COSMIC apps or launcher if cached icons persist.")


def detect_toggle_target(installed: Dict[str, ThemeInfo], targets: Sequence[str] = USER_TARGETS) -> str:
    rows = inspect_status(targets, system=False)
    current_vals = [r["theme"] for r in rows if r["theme"] and r["target"] != "flatpak"]
    active = next((v for v in current_vals if v.startswith("diecut-")), None)
    if active is None:
        return "diecut-arcade" if "diecut-arcade" in installed else "diecut-papercraft"
    if active.startswith("diecut-papercraft"):
        cand = "diecut-arcade" + active[len("diecut-papercraft"):]
    elif active.startswith("diecut-arcade"):
        cand = "diecut-papercraft" + active[len("diecut-arcade"):]
    else:
        cand = "diecut-arcade"
    if cand in installed:
        return cand
    fallback = "diecut-arcade" if "papercraft" in active else "diecut-papercraft"
    if fallback in installed:
        return fallback
    return cand


def prompt_choice(prompt: str, default: str) -> str:
    sys.stderr.write(f"{prompt} [{default}]: ")
    sys.stderr.flush()
    line = sys.stdin.readline()
    if not line:
        return default
    ans = line.strip()
    return ans if ans else default


def interactive_wizard() -> int:
    all_themes = discover_themes(include_user=True, include_all=False)
    diecut_list = sorted(k for k, v in all_themes.items() if v.is_diecut)
    choices = diecut_list if diecut_list else sorted(all_themes.keys())
    if not choices:
        print("No icon themes found in XDG icon directories.", file=sys.stderr)
        return 1

    detected = detect_desktops()
    print("=== diecut theme switcher ===", file=sys.stderr)
    print(f"Detected desktop: {', '.join(detected) if detected else 'unknown'}", file=sys.stderr)
    print("Available themes:", file=sys.stderr)
    for i, name in enumerate(choices, 1):
        info = all_themes[name]
        print(f"  {i:>2}) {name}  ({info.scope}, {info.display_name})", file=sys.stderr)
    print("   *) Or type any installed theme name (e.g. Papirus-Dark)", file=sys.stderr)

    raw = prompt_choice("Select theme number or name", choices[0])
    if raw.isdigit() and 1 <= int(raw) <= len(choices):
        chosen = choices[int(raw) - 1]
    else:
        chosen = THEME_SHORTHANDS.get(raw.lower(), raw)

    print("Scope:", file=sys.stderr)
    print("  1) All detected configs across DEs/toolkits", file=sys.stderr)
    print("  2) Current DE only (--de auto)", file=sys.stderr)
    print("  3) Specific target(s) (e.g. gnome,gtk3,kde,qt6,cosmic,xfce)", file=sys.stderr)
    scope_ans = prompt_choice("Select scope", "1")
    de: Optional[str] = None
    only: Optional[List[str]] = None
    if scope_ans == "2":
        de = "auto"
    elif scope_ans == "3":
        raw_t = prompt_choice("Targets (comma-separated)", "gnome,gtk3,gtk4")
        only = [raw_t]

    flat_ans = prompt_choice("Grant Flatpak user read access to icon dir? (y/N)", "n").lower()
    include_flatpak = flat_ans in ("y", "yes")

    targets = resolve_targets(only, None, de, include_flatpak)
    rc, results, snap, actions, warnings = apply_theme(chosen, targets)
    print_results(chosen, results, snap, actions, warnings, dry_run=False, as_json=False)
    return rc


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _add_scope_args(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--target", "--only", dest="only", action="append",
        help="Target(s) to manage (comma-separated or repeatable): "
             + ", ".join([*ALL_TARGETS, "all"]),
    )
    p.add_argument(
        "--exclude", action="append",
        help="Target(s) to skip (comma-separated or repeatable)",
    )
    p.add_argument(
        "--de",
        help="Desktop profile (auto, all, " + ", ".join(sorted(DE_PROFILES.keys())) + ")",
    )
    p.add_argument(
        "--system", action="store_true",
        help="Manage system-wide defaults under /etc (requires root; theme must be in /usr/share/icons or /usr/local/share/icons)",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="switch_theme.py",
        description="Switch icon theme across Linux DEs/toolkits (GNOME, GTK 2/3/4, KDE, Qt5/6, COSMIC, XFCE, Cinnamon, MATE, LXQt, LXDE, xsettingsd) or system-wide.",
        epilog=(
            "Examples:\n"
            "  ./switch_theme.py                                 # interactive picker on a TTY\n"
            "  ./switch_theme.py status                          # inspect current theme across all DEs\n"
            "  ./switch_theme.py list                            # list installed diecut themes\n"
            "  ./switch_theme.py diecut-papercraft               # switch everywhere detected\n"
            "  ./switch_theme.py set arcade --de kde             # switch KDE/Qt/GTK only\n"
            "  ./switch_theme.py set --variant papercraft --preset nord --flatpak\n"
            "  ./switch_theme.py toggle                          # flip papercraft <-> arcade\n"
            "  ./switch_theme.py set diecut-arcade-nord --system --dry-run\n"
            "  ./switch_theme.py restore latest                  # roll back last switch\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="cmd")

    p_set = sub.add_parser("set", help="Set the active icon theme")
    p_set.add_argument("theme", nargs="?", help="Theme name (or shorthand: papercraft, arcade)")
    p_set.add_argument("--variant", choices=["papercraft", "arcade"], help="Select diecut variant")
    p_set.add_argument("--preset", help="Preset slug suffix (e.g. nord, gruvbox-dark)")
    _add_scope_args(p_set)
    p_set.add_argument("--create", action="store_true", help="Create missing config files for selected targets")
    p_set.add_argument("--cosmic-bundles", action="store_true", help="Also update saved CosmicThemeBundle.* presets (active Dark/Light always included)")
    p_set.add_argument("--flatpak", action="store_true", help="Grant Flatpak apps read-only access to the icon dir")
    p_set.add_argument("--force", action="store_true", help="Proceed even if theme is not found in expected icon dirs")
    p_set.add_argument("--no-backup", action="store_true", help="Skip creating a rollback snapshot")
    p_set.add_argument("--no-refresh", action="store_true", help="Skip icon-cache rebuild and daemon reload signals")
    p_set.add_argument("--dry-run", action="store_true", help="Preview changes without modifying anything")
    p_set.add_argument("--json", action="store_true", help="Emit JSON output")

    p_tog = sub.add_parser("toggle", help="Swap active diecut-papercraft <-> diecut-arcade (keeping preset suffix)")
    _add_scope_args(p_tog)
    p_tog.add_argument("--create", action="store_true")
    p_tog.add_argument("--cosmic-bundles", action="store_true")
    p_tog.add_argument("--flatpak", action="store_true")
    p_tog.add_argument("--no-backup", action="store_true")
    p_tog.add_argument("--no-refresh", action="store_true")
    p_tog.add_argument("--dry-run", action="store_true")
    p_tog.add_argument("--json", action="store_true")

    p_stat = sub.add_parser("status", help="Show active icon theme across detected DEs/toolkits")
    _add_scope_args(p_stat)
    p_stat.add_argument("--json", action="store_true")

    p_list = sub.add_parser("list", help="List installed icon themes")
    p_list.add_argument("--all", action="store_true", help="Include non-diecut themes")
    p_list.add_argument("--system", action="store_true", help="Only inspect system icon directories")
    p_list.add_argument("--json", action="store_true")

    p_bkp = sub.add_parser("backups", help="List saved rollback snapshots")
    p_bkp.add_argument("--system", action="store_true")
    p_bkp.add_argument("--json", action="store_true")

    p_res = sub.add_parser("restore", help="Restore config values from a rollback snapshot")
    p_res.add_argument("backup_id", nargs="?", default="latest", help="Snapshot ID or 'latest'")
    p_res.add_argument("--system", action="store_true")
    p_res.add_argument("--dry-run", action="store_true")
    p_res.add_argument("--no-refresh", action="store_true")
    p_res.add_argument("--json", action="store_true")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    if not raw:
        if sys.stdin.isatty():
            return interactive_wizard()
        raw = ["status"]
    elif raw[0] not in SUBCOMMANDS and not raw[0].startswith("-"):
        raw = ["set", *raw]

    parser = build_parser()
    args = parser.parse_args(raw)

    try:
        if args.cmd == "list":
            themes = discover_themes(include_user=not args.system, include_all=True)
            items = [v for v in themes.values() if args.all or v.is_diecut]
            if args.json:
                print(json.dumps([
                    {
                        "name": t.name,
                        "display_name": t.display_name,
                        "scope": t.scope,
                        "path": str(t.path),
                        "is_symlink": t.is_symlink,
                        "resolved_path": str(t.resolved_path),
                        "inherits": t.inherits,
                        "contexts": t.contexts,
                        "is_diecut": t.is_diecut,
                    }
                    for t in items
                ], indent=2))
            elif not items:
                print("No matching icon themes found. (Pass --all to list system themes.)")
            else:
                for t in items:
                    link_note = f" -> {t.resolved_path}" if t.is_symlink else ""
                    print(f"{t.name:<34} [{t.scope:<6}] {t.display_name}  ({t.path}{link_note})")
            return 0

        if args.cmd == "status":
            targets = resolve_targets(args.only, args.exclude, args.de, include_flatpak=True)
            rows = inspect_status(targets, system=args.system)
            detected = detect_desktops()
            active_values = sorted({r["theme"] for r in rows if r["theme"] and r["target"] != "flatpak"})
            consistent = len(active_values) <= 1
            if args.json:
                print(json.dumps({
                    "distro_family": detect_distro_family(),
                    "detected_desktops": detected,
                    "system": args.system,
                    "consistent": consistent,
                    "active_themes": active_values,
                    "entries": rows,
                }, indent=2))
            else:
                print(f"Distro family: {detect_distro_family()} | Desktop: {', '.join(detected) if detected else 'unknown'}")
                for r in rows:
                    theme_txt = r["theme"] or "-"
                    extra = []
                    if r["installed"] == "missing":
                        extra.append("MISSING")
                    if r["note"]:
                        extra.append(r["note"])
                    note_txt = f"  ({'; '.join(extra)})" if extra else ""
                    print(f"  {r['target']:<11} {theme_txt:<30} [{r['source']}]{note_txt}")
                if not consistent:
                    print(f"\nMismatch detected across configs: {', '.join(active_values)}")
                elif active_values:
                    print(f"\nConsistent active theme: {active_values[0]}")
            return 0

        if args.cmd == "backups":
            snaps = list_backups(system=args.system)
            if args.json:
                print(json.dumps(snaps, indent=2))
            elif not snaps:
                print(f"No backups found in {backup_root(args.system)}.")
            else:
                for s in snaps:
                    count = len(s.get("entries", []))
                    print(f"{s['id']}  {s.get('created_at', '')}  theme={s.get('theme', '?')}  entries={count}")
            return 0

        if args.cmd == "restore":
            rc, results = restore_backup(
                args.backup_id,
                system=args.system,
                dry_run=args.dry_run,
                no_refresh=args.no_refresh,
            )
            if args.json:
                print(json.dumps({
                    "backup_id": args.backup_id,
                    "dry_run": args.dry_run,
                    "results": [r.__dict__ for r in results],
                }, indent=2))
            else:
                tag = "[dry-run] " if args.dry_run else ""
                print(f"{tag}Restore {args.backup_id}:")
                for r in results:
                    print(f"  {r.status:<9} {r.target}  ({r.detail})")
            return rc

        if args.cmd == "set":
            installed = discover_themes(include_user=not args.system, include_all=True)
            theme = resolve_theme_name(args.theme, args.variant, args.preset, installed)
            targets = resolve_targets(args.only, args.exclude, args.de, include_flatpak=args.flatpak)
            rc, results, snap, actions, warnings = apply_theme(
                theme,
                targets,
                system=args.system,
                create=args.create,
                cosmic_bundles=args.cosmic_bundles,
                force=args.force,
                dry_run=args.dry_run,
                no_backup=args.no_backup,
                no_refresh=args.no_refresh,
            )
            print_results(theme, results, snap, actions, warnings, args.dry_run, args.json)
            return rc

        if args.cmd == "toggle":
            if args.system:
                raise ValueError("toggle is for user sessions; use 'set <theme> --system' for /etc defaults.")
            installed = discover_themes(include_user=True, include_all=True)
            targets = resolve_targets(args.only, args.exclude, args.de, include_flatpak=args.flatpak)
            theme = detect_toggle_target(installed, targets)
            rc, results, snap, actions, warnings = apply_theme(
                theme,
                targets,
                system=False,
                create=args.create,
                cosmic_bundles=args.cosmic_bundles,
                dry_run=args.dry_run,
                no_backup=args.no_backup,
                no_refresh=args.no_refresh,
            )
            print_results(theme, results, snap, actions, warnings, args.dry_run, args.json)
            return rc

    except (ValueError, FileNotFoundError, PermissionError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
