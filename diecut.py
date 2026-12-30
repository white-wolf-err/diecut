#!/usr/bin/env python3
"""diecut — render .svg.tpl Papercraft templates into a Freedesktop icon theme."""

from __future__ import annotations

import argparse
import colorsys
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent

DEFAULT_TOKYO_NIGHT = {
    "icon_main": "#7aa2f7",
    "icon_main_end": "#8faef6",
    "icon_mark": "#bb9af7",
    "icon_paper": "#c0caf5",
    "icon_body": "#1a1b26",
    "icon_edge": "#414868",
    "icon_ink": "#565f89",
    "icon_shadow": "#0e0e14",
    "icon_contrast": "#0e0e14",
    "icon_red": "#f7768e",
    "icon_orange": "#eb927b",
}

TOKEN_NAMES = tuple(DEFAULT_TOKYO_NIGHT.keys())
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
TOKEN_RE = re.compile(r"\{\{\s*(\w+)\s*\}\}")


def _hex_to_rgb01(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]


def _rgb01_to_hex(r: float, g: float, b: float) -> str:
    return "#{:02x}{:02x}{:02x}".format(
        max(0, min(255, int(r * 255 + 0.5))),
        max(0, min(255, int(g * 255 + 0.5))),
        max(0, min(255, int(b * 255 + 0.5))),
    )


def _normalize_color(val: str) -> str | None:
    s = val.strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", s):
        return s.lower()
    if re.fullmatch(r"#[0-9a-fA-F]{8}", s):
        return s[:7].lower()
    if re.fullmatch(r"0x[0-9a-fA-F]{8}", s):
        return ("#" + s[4:10]).lower()
    m = re.fullmatch(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*[\d.]+)?\s*\)", s, re.I)
    if m:
        r, g, b = (min(255, int(x)) for x in m.groups())
        return f"#{r:02x}{g:02x}{b:02x}"
    return None


def _mix(a: str, b: str, p: float) -> str:
    ar, ag, ab = _hex_to_rgb01(a)
    br, bg, bb = _hex_to_rgb01(b)
    return _rgb01_to_hex(ar * (1 - p) + br * p, ag * (1 - p) + bg * p, ab * (1 - p) + bb * p)


def _dist(a: str, b: str) -> float:
    ar, ag, ab = _hex_to_rgb01(a)
    br, bg, bb = _hex_to_rgb01(b)
    return ((ar - br) ** 2 + (ag - bg) ** 2 + (ab - bb) ** 2) ** 0.5


def _hls(h: str) -> tuple[float, float, float]:
    hue, light, sat = colorsys.rgb_to_hls(*_hex_to_rgb01(h))
    return hue * 360.0, light, sat


def _from_hls(hue_deg: float, light: float, sat: float) -> str:
    r, g, b = colorsys.hls_to_rgb((hue_deg % 360.0) / 360.0, light, sat)
    return _rgb01_to_hex(r, g, b)


def _hue_gap(a: str, b: str) -> float:
    d = abs(_hls(a)[0] - _hls(b)[0])
    return 360.0 - d if d > 180.0 else d


def load_config(config_path: pathlib.Path | None) -> tuple[dict, dict[str, str]]:
    cfg: dict = {}
    if config_path is None:
        xdg = pathlib.Path(os.environ.get("XDG_CONFIG_HOME", pathlib.Path.home() / ".config"))
        for candidate in (xdg / "diecut" / "diecut.toml", ROOT / "diecut.toml"):
            if candidate.is_file():
                config_path = candidate
                break
    if config_path is not None and config_path.is_file():
        with config_path.open("rb") as f:
            cfg = tomllib.load(f)

    theme_cfg = {
        "name": "diecut-papercraft",
        "display_name": "diecut Papercraft",
        "comment": "Dynamic Papercraft-style icon theme rendered from diecut.toml",
        "inherits": ["Papirus-Dark", "Adwaita", "hicolor"],
    }
    theme_cfg.update(cfg.get("theme", {}))
    raw_pal = {k: str(v) for k, v in cfg.get("palette", {}).items()}
    norm = {k: (_normalize_color(v) or v) for k, v in raw_pal.items()}

    # If base keys exist, derive missing roles using Omarchy's palette rules.
    has_base = all(HEX_RE.match(norm.get(k, "")) for k in ("background", "foreground", "accent"))
    resolved = dict(DEFAULT_TOKYO_NIGHT)
    if has_base:
        bg, fg, acc = norm["background"], norm["foreground"], norm["accent"]
        mode = norm.get("mode", "dark").lower()
        if mode == "light":
            # Offset paper slightly from pure light bg so outer paper shapes stay visible.
            paper = _mix(bg, fg, 0.14)
            lb = norm.get("lighter_background", "")
            body = lb if HEX_RE.match(lb) and _dist(lb, bg) > 0.02 else _mix(bg, fg, 0.06)
            db = norm.get("dark_background", "")
            shadow = _mix(db if HEX_RE.match(db) and _dist(db, bg) > 0.02 else _mix(bg, fg, 0.1), fg, 0.35)
            contrast = fg
        else:
            bf = norm.get("bright_foreground", "")
            paper = bf if HEX_RE.match(bf) and _dist(bf, bg) > 0.3 else fg
            body = bg
            darker = norm.get("darker_background", "")
            shadow = darker if HEX_RE.match(darker) and _hls(darker)[1] <= _hls(bg)[1] + 0.05 else _mix(bg, "#000000", 0.5)
            contrast = shadow

        if HEX_RE.match(norm.get("icon_paper", "")):
            paper = norm["icon_paper"]
        if HEX_RE.match(norm.get("icon_body", "")):
            body = norm["icon_body"]
        if HEX_RE.match(norm.get("icon_shadow", "")):
            shadow = norm["icon_shadow"]
        if mode != "light":
            contrast = shadow

        muted = norm.get("muted", "")
        edge = (
            muted
            if HEX_RE.match(muted)
            and _dist(muted, body) > 0.08
            and _dist(muted, paper) > 0.15
            and _dist(muted, fg) > 0.05
            else _mix(body, fg, 0.25)
        )
        df = norm.get("dark_foreground", "")
        ink = df if HEX_RE.match(df) and _dist(df, paper) > 0.15 else _mix(paper, body, 0.55)

        main = acc
        blue = norm.get("blue", "")
        if (_hls(main)[2] < 0.2 or _dist(main, paper) <= 0.25) and HEX_RE.match(blue):
            main = blue
        if HEX_RE.match(norm.get("icon_main", "")):
            main = norm["icon_main"]

        mark = ""
        for keys, lo, hi in (
            (("bright_magenta", "magenta"), 245, 290),
            (("yellow", "bright_yellow", "green", "orange"), 30, 55),
        ):
            for k in keys:
                c = norm.get(k, "")
                if HEX_RE.match(c) and _hls(c)[2] >= 0.12 and lo <= _hls(c)[0] <= hi and _hue_gap(c, main) >= 25:
                    mark = c
                    break
            if mark:
                break
        if not mark:
            mark = _from_hls(_hls(main)[0] + 40.0, _hls(main)[1], _hls(main)[2]) if _hls(main)[2] >= 0.2 else _mix(fg, edge, 0.5)

        red = norm.get("red", "")
        if not HEX_RE.match(red):
            red = _from_hls(355.0, max(0.5, min(0.65, _hls(main)[1])), max(0.55, _hls(main)[2]))
        orange = norm.get("orange", "")
        if not HEX_RE.match(orange):
            orange = _from_hls(25.0, max(0.5, min(0.65, _hls(main)[1])), max(0.55, _hls(main)[2]))

        resolved = {
            "icon_main": main,
            "icon_main_end": _mix(main, paper, 0.3),
            "icon_mark": mark,
            "icon_paper": paper,
            "icon_body": body,
            "icon_edge": edge,
            "icon_ink": ink,
            "icon_shadow": shadow,
            "icon_contrast": contrast,
            "icon_red": red,
            "icon_orange": orange,
        }

    # Direct icon_* overrides always win.
    for key in TOKEN_NAMES:
        val = norm.get(key, "")
        if val:
            if not HEX_RE.match(val):
                raise SystemExit(f"Invalid color for {key}: {val!r}")
            resolved[key] = val

    return theme_cfg, resolved


def render_template(text: str, palette: dict[str, str]) -> str:
    def repl(m: re.Match[str]) -> str:
        key = m.group(1)
        if key not in palette:
            raise ValueError(f"Unknown template token: {{{{ {key} }}}}")
        return palette[key]

    return TOKEN_RE.sub(repl, text)


def collect_sources(
    variant: str,
    include_generated: bool,
    use_reference: bool | None = None,
) -> dict[str, dict[str, pathlib.Path]]:
    """Return {context: {icon_name: path}} with highest-priority source winning.

    For arcade, reference/ (16x16 chunky + older boxed icons) is skipped by default so
    every icon stays at a uniform crisp 24x24 grid from generated/arcade + icons/arcade.
    """
    if use_reference is None:
        use_reference = variant == "papercraft"

    result: dict[str, dict[str, pathlib.Path]] = {"apps": {}}
    # Low -> high priority so later entries overwrite earlier ones.
    layers: list[tuple[str, pathlib.Path, str | None]] = []
    if include_generated:
        gen_root = ROOT / "generated" / variant
        for ctx in ("apps", "places", "mimetypes", "devices", "emblems"):
            d = gen_root / ctx
            if d.is_dir():
                layers.append((ctx, d, None))
        # Also accept flat generated/<variant>/*.svg.tpl as apps
        if gen_root.is_dir():
            layers.append(("apps", gen_root, "flat"))

    if use_reference:
        layers.append(("apps", ROOT / "reference" / "omarchy" / "icons" / variant, "flat"))

    layers.append(("apps", ROOT / "icons" / variant, "flat"))
    for ctx in ("apps", "places", "mimetypes", "devices", "emblems"):
        d = ROOT / "icons" / variant / ctx
        if d.is_dir():
            layers.append((ctx, d, None))

    for ctx, directory, mode in layers:
        if not directory.is_dir():
            continue
        bucket = result.setdefault(ctx, {})
        for p in sorted(directory.iterdir()):
            if not p.is_file() or p.is_symlink():
                continue
            if p.name.endswith(".svg.tpl"):
                bucket[p.name[:-8]] = p
            elif p.name.endswith(".svg") and mode is not None:
                bucket[p.name[:-4]] = p
    return {k: v for k, v in result.items() if v}


def load_aliases() -> dict[str, dict[str, str]]:
    aliases: dict[str, dict[str, str]] = {}
    aliases_file = ROOT / "manifests" / "aliases.toml"
    if aliases_file.is_file():
        with aliases_file.open("rb") as f:
            data = tomllib.load(f)
        for ctx, mapping in data.items():
            if isinstance(mapping, dict):
                aliases.setdefault(ctx, {}).update({str(k): str(v) for k, v in mapping.items()})

    links_file = ROOT / "manifests" / "papirus-links.json"
    if links_file.is_file():
        data = json.loads(links_file.read_text(encoding="utf-8"))
        for ctx, mapping in data.items():
            if isinstance(mapping, dict):
                bucket = aliases.setdefault(ctx, {})
                for k, v in mapping.items():
                    bucket.setdefault(str(k), str(v))
    return aliases


def compute_build_hash(
    theme_cfg: dict,
    palette: dict[str, str],
    sources: dict[str, dict[str, pathlib.Path]],
    aliases: dict[str, dict[str, str]],
) -> str:
    h = hashlib.sha256()
    h.update(json.dumps({"theme": theme_cfg, "palette": palette}, sort_keys=True).encode())
    for ctx in sorted(sources):
        for name in sorted(sources[ctx]):
            p = sources[ctx][name]
            st = p.stat()
            h.update(f"{ctx}/{name}:{st.st_mtime_ns}:{st.st_size}\n".encode())
    h.update(json.dumps(aliases, sort_keys=True).encode())
    return h.hexdigest()


def make_index_theme(theme_cfg: dict, contexts: list[str]) -> str:
    ctx_map = {
        "apps": "Applications",
        "places": "Places",
        "mimetypes": "MimeTypes",
        "devices": "Devices",
        "emblems": "Emblems",
    }
    dirs = [f"scalable/{c}" for c in contexts]
    inherits = ",".join(theme_cfg.get("inherits", ["Papirus-Dark", "Adwaita", "hicolor"]))
    lines = [
        "[Icon Theme]",
        f"Name={theme_cfg['display_name']}",
        f"Comment={theme_cfg['comment']}",
        f"Inherits={inherits}",
        f"Directories={','.join(dirs)}",
        "",
    ]
    for c in contexts:
        sz = "32" if c == "emblems" else "64"
        lines.extend(
            [
                f"[scalable/{c}]",
                f"Size={sz}",
                "MinSize=16",
                "MaxSize=512",
                "Type=Scalable",
                f"Context={ctx_map.get(c, 'Applications')}",
                "",
            ]
        )
    return "\n".join(lines)


def cmd_palette(args: argparse.Namespace) -> int:
    theme_cfg, pal = load_config(args.config)
    print(f"# {theme_cfg['display_name']}")
    for k in TOKEN_NAMES:
        print(f"{k} = \"{pal[k]}\"")
    return 0


def variant_theme_cfg(base_cfg: dict, variant: str) -> dict:
    cfg = dict(base_cfg)
    if variant == "arcade":
        cfg["name"] = "diecut-arcade"
        cfg["display_name"] = "diecut Arcade"
        cfg["comment"] = "Dynamic 24x24 Arcade pixel-art icon theme rendered from diecut.toml"
    return cfg


def cmd_lint(args: argparse.Namespace) -> int:
    variants = ["papercraft", "arcade"] if args.variant == "both" else [args.variant]
    total = 0
    errors: list[str] = []
    for var in variants:
        sources = collect_sources(var, include_generated=args.include_generated)
        for ctx, items in sorted(sources.items()):
            for name, path in sorted(items.items()):
                if not path.name.endswith(".svg.tpl"):
                    continue
                total += 1
                txt = path.read_text(encoding="utf-8", errors="replace")
                try:
                    rendered = render_template(txt, DEFAULT_TOKYO_NIGHT)
                    ET.fromstring(rendered)
                except Exception as exc:
                    errors.append(f"{var}/{ctx}/{name} ({path}): {exc}")
                    continue
                for forbidden in ("<filter", "<style"):
                    if forbidden in txt:
                        errors.append(f"{var}/{ctx}/{name}: contains {forbidden}")
                # Reject literal hex colors in paint attributes/properties (ignore #id refs like xlink:href="#abc123").
                for m_hex in re.finditer(
                    r"""(?:fill|stroke|stop-color|flood-color|lighting-color|color)\s*[:=]\s*["']?\s*(#[0-9a-fA-F]{3,8})\b""",
                    txt,
                    re.I,
                ):
                    errors.append(f"{var}/{ctx}/{name}: contains literal hex color {m_hex.group(1)}")
    print(f"Linted {total} .svg.tpl templates across {','.join(variants)} ({len(errors)} issue(s)).")
    for e in errors[:40]:
        print(f"  - {e}")
    return 1 if errors else 0


def _build_one(variant: str, base_cfg: dict, palette: dict[str, str], args: argparse.Namespace) -> int:
    theme_cfg = variant_theme_cfg(base_cfg, variant)
    out_dir = (args.output if (args.output and args.variant != "both") else (ROOT / "dist" / theme_cfg["name"])).resolve()
    sources = collect_sources(variant, include_generated=args.include_generated)
    aliases = load_aliases()
    build_hash = compute_build_hash(theme_cfg, palette, sources, aliases)

    stamp_file = out_dir / ".diecut-hash"
    if not args.force and stamp_file.is_file() and stamp_file.read_text(encoding="utf-8").strip() == build_hash:
        print(f"Up to date: {out_dir} (hash {build_hash[:10]})")
        return 0

    out_dir.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = pathlib.Path(tempfile.mkdtemp(prefix=f".{out_dir.name}.", dir=out_dir.parent))
    os.chmod(tmp_dir, 0o755)
    backup_dir: pathlib.Path | None = None
    rendered_count = 0
    link_count = 0

    try:
        contexts = sorted(sources.keys())
        available_by_ctx: dict[str, set[str]] = {}
        # Pass 1: render all real SVGs across every context so cross-dir symlinks can resolve.
        for ctx in contexts:
            dest_ctx = tmp_dir / "scalable" / ctx
            dest_ctx.mkdir(parents=True, exist_ok=True)
            available: set[str] = set()
            for name, src in sorted(sources[ctx].items()):
                dst = dest_ctx / f"{name}.svg"
                if src.name.endswith(".svg.tpl"):
                    rendered = render_template(src.read_text(encoding="utf-8"), palette)
                    dst.write_text(rendered, encoding="utf-8")
                else:
                    shutil.copy2(src, dst)
                    os.chmod(dst, 0o644)
                available.add(name)
                rendered_count += 1
            available_by_ctx[ctx] = available

        def _resolve_alias(start_ctx: str, start_target: str) -> tuple[str, str] | None:
            seen: set[tuple[str, str]] = set()
            cur_ctx = start_ctx
            cur_name = start_target
            while True:
                if cur_name.startswith("../"):
                    parts = cur_name.split("/")
                    if len(parts) != 3:
                        return None
                    cur_ctx, cur_name = parts[1], parts[2]
                key = (cur_ctx, cur_name)
                if key in seen:
                    return None
                seen.add(key)
                if cur_name in available_by_ctx.get(cur_ctx, ()):
                    return key
                ctx_map = aliases.get(cur_ctx, {})
                if cur_name in ctx_map:
                    cur_name = ctx_map[cur_name]
                    continue
                return None

        # Pass 2: create same-context and relative cross-context symlinks.
        for ctx in contexts:
            dest_ctx = tmp_dir / "scalable" / ctx
            available = available_by_ctx[ctx]
            ctx_aliases = aliases.get(ctx, {})
            for alias, target in sorted(ctx_aliases.items()):
                if alias in available:
                    continue
                resolved = _resolve_alias(ctx, target)
                if resolved is None:
                    continue
                t_ctx, t_name = resolved
                link_target = f"{t_name}.svg" if t_ctx == ctx else f"../{t_ctx}/{t_name}.svg"
                os.symlink(link_target, dest_ctx / f"{alias}.svg")
                link_count += 1

        (tmp_dir / "index.theme").write_text(make_index_theme(theme_cfg, contexts), encoding="utf-8")
        (tmp_dir / ".diecut-hash").write_text(build_hash + "\n", encoding="utf-8")

        if out_dir.exists():
            backup_dir = out_dir.parent / f".{out_dir.name}.bak.{os.getpid()}"
            os.rename(out_dir, backup_dir)
        os.rename(tmp_dir, out_dir)
        if backup_dir and backup_dir.exists():
            shutil.rmtree(backup_dir)
    except Exception:
        if tmp_dir.exists():
            shutil.rmtree(tmp_dir)
        if backup_dir and backup_dir.exists() and not out_dir.exists():
            os.rename(backup_dir, out_dir)
        raise

    if args.cache and shutil.which("gtk-update-icon-cache"):
        subprocess.run(["gtk-update-icon-cache", "-f", "-t", str(out_dir)], check=False)

    print(
        f"Built {out_dir}: {rendered_count} SVGs + {link_count} symlinks "
        f"(hash {build_hash[:10]}, variant={variant}, generated={args.include_generated})"
    )
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    base_cfg, palette = load_config(args.config)
    variants = ["papercraft", "arcade"] if args.variant == "both" else [args.variant]
    rc = 0
    for var in variants:
        rc |= _build_one(var, base_cfg, palette, args)
    return rc


def main() -> int:
    parser = argparse.ArgumentParser(prog="diecut", description="Build dynamic Papercraft icon themes.")
    parser.add_argument("--config", type=pathlib.Path, default=None, help="Path to diecut.toml")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pal = sub.add_parser("palette", help="Print resolved 11-token palette")
    p_pal.set_defaults(func=cmd_palette)

    p_lint = sub.add_parser("lint", help="Validate .svg.tpl templates")
    p_lint.add_argument("--variant", default="papercraft", choices=["papercraft", "arcade", "both"])
    p_lint.add_argument("--include-generated", action="store_true")
    p_lint.set_defaults(func=cmd_lint)

    p_build = sub.add_parser("build", help="Render Freedesktop icon theme into dist/")
    p_build.add_argument("--variant", default="papercraft", choices=["papercraft", "arcade", "both"])
    p_build.add_argument("--output", type=pathlib.Path, default=None)
    p_build.add_argument("--force", action="store_true")
    p_build.add_argument("--include-generated", action="store_true")
    p_build.add_argument("--cache", action="store_true", help="Run gtk-update-icon-cache")
    p_build.set_defaults(func=cmd_build)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
