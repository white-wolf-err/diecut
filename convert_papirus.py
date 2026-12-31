#!/usr/bin/env python3
"""Convert flat Papirus SVGs into diecut's 11-token {{ icon_* }} .svg.tpl format.

Usage:
  ./convert_papirus.py --pilot    # Convert ~24 test icons + render comparison sheet
  ./convert_papirus.py --all      # Convert full Papirus 64x64 sets into generated/papercraft/
"""

from __future__ import annotations

import argparse
import base64
import colorsys
import configparser
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent
def find_papirus_64(explicit: pathlib.Path | None = None) -> pathlib.Path:
    if explicit is not None:
        exp = explicit.expanduser().resolve()
        return exp if exp.name == "64x64" else (exp / "64x64")
    xdg_data = pathlib.Path(os.environ.get("XDG_DATA_HOME", pathlib.Path.home() / ".local/share"))
    candidates = [
        xdg_data / "icons/Papirus/64x64",
        pathlib.Path.home() / ".local/share/icons/Papirus/64x64",
        pathlib.Path("/usr/share/icons/Papirus/64x64"),
        pathlib.Path("/usr/local/share/icons/Papirus/64x64"),
    ]
    for c in candidates:
        if c.is_dir():
            return c
    return candidates[0]


PAPIRUS = find_papirus_64()
GEN_DIR = ROOT / "generated" / "papercraft"
MANIFEST_LINKS = ROOT / "manifests" / "papirus-links.json"

sys.path.insert(0, str(ROOT))
import diecut  # noqa: E402

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")

HEX_COLOR_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
NAMED_COLORS = {
    "black": "#000000",
    "white": "#ffffff",
    "gray": "#808080",
    "grey": "#808080",
    "red": "#ff0000",
    "green": "#008000",
    "blue": "#0000ff",
}
SHAPE_TAGS = {"path", "rect", "circle", "ellipse", "polygon", "polyline", "line"}


def local_tag(el: ET.Element) -> str:
    return el.tag.split("}", 1)[-1] if "}" in el.tag else el.tag


def parse_style(style_str: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for item in style_str.split(";"):
        if ":" not in item:
            continue
        k, v = item.split(":", 1)
        out[k.strip().lower()] = v.strip()
    return out


def format_style(style_map: dict[str, str]) -> str:
    return ";".join(f"{k}:{v}" for k, v in style_map.items() if v != "")


def norm_hex(val: str | None) -> str | None:
    if not val:
        return None
    s = val.strip().lower()
    if s in ("none", "transparent") or s.startswith("url("):
        return None
    if s in NAMED_COLORS:
        return NAMED_COLORS[s]
    m = HEX_COLOR_RE.match(s)
    if m:
        hx = m.group(1)
        if len(hx) == 3:
            return "#" + "".join(c * 2 for c in hx)
        return "#" + hx
    m_rgb = re.fullmatch(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", s)
    if m_rgb:
        r, g, b = (min(255, int(x)) for x in m_rgb.groups())
        return f"#{r:02x}{g:02x}{b:02x}"
    return None


def hex_hls(hx: str) -> tuple[float, float, float]:
    r, g, b = (int(hx[i : i + 2], 16) / 255.0 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360.0, l, s


def hue_dist(h1: float, h2: float) -> float:
    d = abs(h1 - h2)
    return 360.0 - d if d > 180.0 else d


def effective_paint(el: ET.Element, parent_style: dict[str, str], prop: str) -> tuple[str | None, float]:
    st = dict(parent_style)
    if el.get("style"):
        st.update(parse_style(el.get("style", "")))
    val = st.get(prop)
    if val is None:
        val = el.get(prop)
    op = 1.0
    for op_key in ("opacity", f"{prop}-opacity"):
        ov = st.get(op_key) or el.get(op_key)
        if ov is not None:
            try:
                op *= float(ov)
            except ValueError:
                pass
    return val, op


def collect_color_weights(root: ET.Element) -> dict[str, float]:
    weights: dict[str, float] = {}

    def walk(el: ET.Element, pstyle: dict[str, str]) -> None:
        tag = local_tag(el)
        if tag in ("defs", "filter", "style", "clipPath", "mask"):
            return
        st = dict(pstyle)
        if el.get("style"):
            st.update(parse_style(el.get("style", "")))

        if tag in SHAPE_TAGS:
            # Estimate rough visual weight from geometry hints
            w = 1.0
            if tag == "rect":
                try:
                    w = max(0.5, float(el.get("width", 10)) * float(el.get("height", 10)) / 100.0)
                except ValueError:
                    pass
            elif tag == "circle":
                try:
                    r = float(el.get("r", 8))
                    w = max(0.5, 3.14 * r * r / 100.0)
                except ValueError:
                    pass
            elif tag == "path":
                w = max(1.0, len(el.get("d", "")) / 60.0)

            fill_val = st.get("fill", el.get("fill"))
            op_val = 1.0
            for op_key in ("opacity", "fill-opacity"):
                ov = st.get(op_key) or el.get(op_key)
                if ov is not None:
                    try:
                        op_val *= float(ov)
                    except ValueError:
                        pass
            if fill_val is not None or tag != "line":
                hx = norm_hex(fill_val)
                if hx and op_val > 0.35:
                    weights[hx] = weights.get(hx, 0.0) + w * op_val

            stroke_val = st.get("stroke", el.get("stroke"))
            s_op = 1.0
            for op_key in ("opacity", "stroke-opacity"):
                ov = st.get(op_key) or el.get(op_key)
                if ov is not None:
                    try:
                        s_op *= float(ov)
                    except ValueError:
                        pass
            hx_s = norm_hex(stroke_val)
            if hx_s and s_op > 0.35:
                weights[hx_s] = weights.get(hx_s, 0.0) + max(0.5, w * 0.35) * s_op

        for child in el:
            walk(child, st)

    walk(root, {})
    return weights


def build_color_map(weights: dict[str, float]) -> dict[str, str]:
    """Map every opaque Papirus hex in an icon to one of diecut's semantic tokens."""
    cmap: dict[str, str] = {}
    chromatics: list[tuple[str, float, float, float, float]] = []  # (hex, weight, h, l, s)
    neutrals: list[tuple[str, float, float]] = []  # (hex, weight, l)

    for hx, w in weights.items():
        h, l, s = hex_hls(hx)
        if s >= 0.22 and 0.12 < l < 0.93:
            chromatics.append((hx, w, h, l, s))
        else:
            neutrals.append((hx, w, l))

    # Cluster chromatic colors by hue (within 40 degrees).
    clusters: list[list[tuple[str, float, float, float, float]]] = []
    for item in sorted(chromatics, key=lambda x: -x[1]):
        hx, w, h, l, s = item
        placed = False
        for cl in clusters:
            anchor_h = cl[0][2]
            if hue_dist(h, anchor_h) <= 40.0:
                cl.append(item)
                placed = True
                break
        if not placed:
            clusters.append([item])

    clusters.sort(key=lambda cl: -sum(x[1] for x in cl))

    # Assign dominant hue cluster -> icon_main / icon_main_end / (icon_edge or icon_paper)
    for idx, cl in enumerate(clusters):
        shades = sorted(cl, key=lambda x: x[3])  # dark -> light
        if idx == 0:
            total_w = sum(x[1] for x in cl)
            if len(shades) == 1:
                cmap[shades[0][0]] = "{{ icon_main }}"
            elif len(shades) == 2:
                cmap[shades[0][0]] = "{{ icon_main }}"
                cmap[shades[1][0]] = "{{ icon_main_end }}"
            else:
                darkest_frac = (shades[0][1] / total_w) if total_w > 0 else 0.0
                if darkest_frac < 0.30 and shades[0][3] < 0.40:
                    cmap[shades[0][0]] = "{{ icon_edge }}"
                    for mid in shades[1:-1]:
                        cmap[mid[0]] = "{{ icon_main }}"
                    cmap[shades[-1][0]] = "{{ icon_main_end }}"
                else:
                    # Keep dominant saturated silhouettes (e.g. x-office-document) bright.
                    cmap[shades[0][0]] = "{{ icon_main }}"
                    for lighter in shades[1:]:
                        cmap[lighter[0]] = "{{ icon_paper }}" if lighter[3] >= 0.80 else "{{ icon_main_end }}"
        elif idx == 1:
            if len(shades) == 1:
                cmap[shades[0][0]] = "{{ icon_mark }}"
            else:
                cmap[shades[0][0]] = "{{ icon_mark }}"
                for lighter in shades[1:]:
                    cmap[lighter[0]] = "{{ icon_paper }}" if lighter[3] >= 0.72 else "{{ icon_main_end }}"
        else:
            for item in shades:
                if item[3] >= 0.72:
                    cmap[item[0]] = "{{ icon_paper }}"
                elif item[3] <= 0.34:
                    cmap[item[0]] = "{{ icon_edge }}"
                else:
                    cmap[item[0]] = "{{ icon_main_end }}" if idx % 2 == 0 else "{{ icon_mark }}"

    # Rescue pure-dark monochrome silhouettes (e.g. kmines, noiz2sa, input-touchpad)
    # while keeping distinct shades separated (e.g. computer bezel vs screen vs stand).
    has_bright_neutral = any(l >= 0.78 for _, _, l in neutrals)
    if not clusters and not has_bright_neutral and neutrals:
        ordered = sorted(neutrals, key=lambda x: x[2])
        if len(ordered) == 1:
            cmap[ordered[0][0]] = "{{ icon_main }}"
        elif len(ordered) == 2:
            # Darker inner face / bezel contrast (e.g. laptop, phone, tablet).
            cmap[ordered[0][0]] = "{{ icon_edge }}"
            cmap[ordered[1][0]] = "{{ icon_main }}"
        else:
            cmap[ordered[0][0]] = "{{ icon_edge }}"
            for mid in ordered[1:-1]:
                cmap[mid[0]] = "{{ icon_main }}"
            cmap[ordered[-1][0]] = "{{ icon_main_end }}" if ordered[-1][2] < 0.68 else "{{ icon_paper }}"
    else:
        for hx, w, l in neutrals:
            if l >= 0.78:
                cmap[hx] = "{{ icon_paper }}"
            elif l >= 0.54:
                # Large mid-grey cabinets (like Nautilus) read cleaner as icon_body/icon_ink
                cmap[hx] = "{{ icon_ink }}" if w < 10 else "{{ icon_edge }}"
            elif l >= 0.34:
                cmap[hx] = "{{ icon_edge }}"
            elif l >= 0.14:
                cmap[hx] = "{{ icon_body }}"
            else:
                cmap[hx] = "{{ icon_shadow }}"

    return cmap


def normalize_folder_template(root: ET.Element, src_name: str) -> bool:
    """Force all Papirus folder*.svg / user-*-desktop/home.svg into diecut's unified folder style.

    Matches folder-cyan-git.svg:
      - back tab     -> icon_main
      - sheet        -> icon_paper
      - front flap   -> icon_main_end
      - shadows      -> icon_shadow (opacity 0.55)
      - flap emblem  -> icon_contrast (crisp in dark and light themes)
    """
    if not (src_name.startswith("folder") or src_name.startswith("user-")):
        return False

    children = list(root)
    has_tab_back = False
    has_front = False
    for el in children:
        tag = local_tag(el)
        if tag == "path" and ("H 57.2" in el.get("d", "") or "57.2" in el.get("d", "")) and "22.2" in el.get("d", ""):
            has_tab_back = True
        if tag == "rect" and el.get("x") == "4" and el.get("y") in ("21", "22", "20") and el.get("width") == "56":
            has_front = True
    if not (has_tab_back and has_front):
        return False

    for el in children:
        tag = local_tag(el)
        if tag == "title":
            continue
        # Remove subtle white top-bevel highlight paths
        if el.get("fill") == "{{ icon_paper }}" and el.get("opacity"):
            try:
                if float(el.get("opacity", "1")) <= 0.35:
                    root.remove(el)
                    continue
            except ValueError:
                pass
        # Shadows stay icon_shadow
        if el.get("fill") == "{{ icon_shadow }}" and el.get("opacity"):
            continue
        # Peeking white paper sheet
        if tag == "rect" and el.get("x") == "8" and el.get("y") == "16" and el.get("width") == "48":
            el.set("fill", "{{ icon_paper }}")
            continue
        # Back folder tab
        if tag == "path" and ("H 57.2" in el.get("d", "") or "57.2" in el.get("d", "")) and "22.2" in el.get("d", ""):
            el.set("fill", "{{ icon_main }}")
            continue
        # Front folder flap (rect x=4, width=56, height=36 at y=21; skip shadow rects)
        if tag == "rect" and el.get("x") == "4" and el.get("y") == "21" and el.get("width") == "56" and not el.get("opacity"):
            el.set("fill", "{{ icon_main_end }}")
            continue
        # Open-folder front flap path (starts around M 4,y H 60)
        if tag == "rect" and el.get("x") == "4" and el.get("width") == "56" and float(el.get("height", "0") or 0) >= 24 and not el.get("opacity"):
            el.set("fill", "{{ icon_main_end }}")
            continue
        # Any remaining emblem/glyph shapes on top of the front flap -> icon_edge (matches Arcade)
        if tag in SHAPE_TAGS or tag == "g":
            for node in el.iter():
                if local_tag(node) in SHAPE_TAGS or local_tag(node) == "g":
                    if node.get("fill") not in (None, "none", "transparent") and node.get("fill") != "{{ icon_shadow }}":
                        node.set("fill", "{{ icon_edge }}")
                    if node.get("stroke") not in (None, "none", "transparent"):
                        node.set("stroke", "{{ icon_edge }}")
                    if node.get("opacity"):
                        node.attrib.pop("opacity", None)
    return True


def convert_svg_to_template(src: pathlib.Path, title: str | None = None) -> str:
    raw = src.read_text(encoding="utf-8", errors="replace")
    root = ET.fromstring(raw)

    # Remove <filter>, <style>, <mask> if any exist inside Papirus variants.
    for parent in list(root.iter()):
        for child in list(parent):
            if local_tag(child) in ("filter", "style"):
                parent.remove(child)

    # Ensure viewBox + 512x512 output dimensions matching DESIGN.md
    if not root.get("viewBox"):
        w = re.sub(r"[^0-9.]", "", root.get("width", "64")) or "64"
        h = re.sub(r"[^0-9.]", "", root.get("height", "64")) or "64"
        root.set("viewBox", f"0 0 {w} {h}")
    root.set("width", "512")
    root.set("height", "512")

    weights = collect_color_weights(root)
    cmap = build_color_map(weights)

    def remap_element(parent: ET.Element, el: ET.Element, pstyle: dict[str, str]) -> None:
        tag = local_tag(el)
        if tag in ("metadata", "namedview"):
            parent.remove(el)
            return

        st = parse_style(el.get("style", "")) if el.get("style") else {}
        merged = dict(pstyle)
        merged.update(st)

        # Remove filter references
        st.pop("filter", None)
        el.attrib.pop("filter", None)

        # Remap fill/stroke on ALL elements (including <g>, <svg>, <use>), not just SHAPE_TAGS.
        fill_raw = st.get("fill", el.get("fill"))
        fill_hx = norm_hex(fill_raw)
        op_raw = st.get("opacity", el.get("opacity"))
        try:
            op = float(op_raw) if op_raw is not None else 1.0
        except ValueError:
            op = 1.0

        # Drop Papirus's glossy white top-edge bevel highlights (keeps Papercraft flat!)
        if tag in SHAPE_TAGS and fill_hx == "#ffffff" and op <= 0.25:
            parent.remove(el)
            return

        # Papirus uses bare opacity:0.1-0.35 (implicit black) for drop shadows.
        if tag in SHAPE_TAGS and (
            (fill_raw is None and "fill" not in merged and op <= 0.35 and tag != "line")
            or (fill_hx == "#000000" and op <= 0.35)
        ):
            el.set("fill", "{{ icon_shadow }}")
            st.pop("fill", None)
            new_op = "0.55" if op >= 0.18 else "0.35"
            st.pop("opacity", None)
            el.set("opacity", new_op)
        elif fill_hx:
            if fill_hx == "#000000" and 0.35 < op <= 0.70:
                el.set("fill", "{{ icon_edge }}")
                st.pop("opacity", None)
                el.attrib.pop("opacity", None)
            else:
                el.set("fill", cmap.get(fill_hx, "{{ icon_mark }}" if hex_hls(fill_hx)[2] >= 0.22 else "{{ icon_ink }}"))
            st.pop("fill", None)
        elif tag in SHAPE_TAGS and fill_raw is None and "fill" not in merged and tag != "line":
            if 0.35 < op <= 0.70:
                el.set("fill", "{{ icon_edge }}")
                st.pop("opacity", None)
                el.attrib.pop("opacity", None)
            else:
                el.set("fill", "{{ icon_shadow }}")

        stroke_raw = st.get("stroke", el.get("stroke"))
        stroke_hx = norm_hex(stroke_raw)
        if stroke_hx:
            if stroke_hx == "#ffffff" and op <= 0.25:
                st.pop("stroke", None)
                el.attrib.pop("stroke", None)
            elif stroke_hx == "#000000" and 0.35 < op <= 0.70:
                el.set("stroke", "{{ icon_edge }}")
                st.pop("stroke", None)
                st.pop("opacity", None)
                el.attrib.pop("opacity", None)
            else:
                el.set(
                    "stroke",
                    cmap.get(stroke_hx, "{{ icon_mark }}" if hex_hls(stroke_hx)[2] >= 0.22 else "{{ icon_ink }}"),
                )
                st.pop("stroke", None)

        if tag == "stop":
            sc_raw = st.get("stop-color", el.get("stop-color"))
            sc_hx = norm_hex(sc_raw)
            if sc_hx:
                if sc_hx in cmap:
                    el.set("stop-color", cmap[sc_hx])
                else:
                    _, l, s = hex_hls(sc_hx)
                    if l >= 0.78:
                        tok = "{{ icon_paper }}"
                    elif s >= 0.22:
                        tok = "{{ icon_main }}" if l < 0.62 else "{{ icon_main_end }}"
                    elif l <= 0.16:
                        tok = "{{ icon_shadow }}"
                    else:
                        tok = "{{ icon_ink }}"
                    el.set("stop-color", tok)
                st.pop("stop-color", None)
        else:
            # Drop stray Inkscape stop-color / color metadata on non-<stop> elements
            st.pop("stop-color", None)
            el.attrib.pop("stop-color", None)
            if el.attrib.get("color", "").startswith("#"):
                el.attrib.pop("color", None)
            st.pop("color", None)

        if st:
            el.set("style", format_style(st))
        elif "style" in el.attrib:
            del el.attrib["style"]

        for child in list(el):
            remap_element(el, child, merged)

    for child in list(root):
        remap_element(root, child, {})

    normalize_folder_template(root, src.name[:-4] if src.name.endswith(".svg") else src.name)

    # Add <title> cleanly if absent
    if not any(local_tag(c) == "title" for c in root):
        t = ET.Element(f"{{{SVG_NS}}}title")
        t.text = title or src.stem
        root.insert(0, t)

    out = ET.tostring(root, encoding="unicode")
    leaks = [m.group(0) for m in re.finditer(r'(?<!href=")(?<!xlink:href=")#[0-9a-fA-F]{3,8}\b', out)]
    if leaks:
        print(f"WARN hex leak in {src.name}: {sorted(set(leaks))}")
    return out + "\n"


def svg_to_b64(svg_text: str, size: int, tmp: pathlib.Path, key: str) -> str:
    sp = tmp / f"{key}.svg"
    pp = tmp / f"{key}.png"
    sp.write_text(svg_text, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), str(sp), "-o", str(pp)], check=True)
    return base64.b64encode(pp.read_bytes()).decode("ascii")


def find_user_papirus_apps() -> list[tuple[str, str]]:
    """Return installed visible apps covered by Papirus (not in reference/)."""
    dirs = [
        pathlib.Path("/usr/share/applications"),
        pathlib.Path.home() / ".local/share/applications",
        pathlib.Path.home() / ".local/share/flatpak/exports/share/applications",
        pathlib.Path("/var/lib/flatpak/exports/share/applications"),
    ]
    ref_names = {
        p.name[:-8].lower()
        for p in (ROOT / "reference/omarchy/icons/papercraft").glob("*.svg.tpl")
    } | {
        p.name[:-8].lower()
        for p in (ROOT / "icons/papercraft/apps").glob("*.svg.tpl")
    }
    pap_map = {
        (p.name[:-4] if p.name.endswith(".svg") else p.name).lower(): (
            p.name[:-4] if p.name.endswith(".svg") else p.name
        )
        for p in (PAPIRUS / "apps").glob("*.svg")
    }
    seen: set[str] = set()
    hits: list[tuple[str, str]] = []
    for d in dirs:
        if not d.is_dir():
            continue
        for p in sorted(d.glob("*.desktop")):
            if p.name in seen:
                continue
            seen.add(p.name)
            cp = configparser.ConfigParser(interpolation=None)
            try:
                cp.read(p, encoding="utf-8")
                s = cp["Desktop Entry"]
                if s.get("NoDisplay", "").lower() == "true" or s.get("Hidden", "").lower() == "true":
                    continue
                icon = s.get("Icon", "").strip()
                if not icon:
                    continue
                name = pathlib.Path(icon).name
                for ext in (".svg", ".png", ".xpm"):
                    if name.lower().endswith(ext):
                        name = name[: -len(ext)]
                k = name.lower()
                if k in ref_names or k not in pap_map:
                    continue
                hits.append((s.get("Name", p.stem), pap_map[k]))
            except Exception:
                continue
    return hits


def cmd_pilot() -> int:
    _, tn = diecut.load_config(ROOT / "diecut.toml")
    gb = {
        "icon_main": "#83a598",
        "icon_main_end": "#a8bdb5",
        "icon_mark": "#d3869b",
        "icon_paper": "#ebdbb2",
        "icon_body": "#282828",
        "icon_edge": "#504945",
        "icon_ink": "#7c6f64",
        "icon_shadow": "#181818",
        "icon_contrast": "#181818",
        "icon_red": "#fb4934",
        "icon_orange": "#fe8019",
    }

    handcrafted = [
        ("Alacritty", ROOT / "reference/omarchy/icons/papercraft/Alacritty.svg.tpl"),
        ("Firefox", ROOT / "reference/omarchy/icons/papercraft/firefox.svg.tpl"),
        ("Ghostty", ROOT / "reference/omarchy/icons/papercraft/com.mitchellh.ghostty.svg.tpl"),
        ("Yazi", ROOT / "icons/papercraft/apps/yazi.svg.tpl"),
        ("Opera GX", ROOT / "icons/papercraft/apps/opera-gx.svg.tpl"),
        ("Helium", ROOT / "icons/papercraft/apps/helium-browser.svg.tpl"),
    ]

    user_hits = find_user_papirus_apps()
    selected_apps: list[tuple[str, pathlib.Path]] = []
    seen_real: set[pathlib.Path] = set()
    for disp, stem in user_hits:
        p = (PAPIRUS / "apps" / f"{stem}.svg").resolve()
        if p.is_file() and p not in seen_real:
            seen_real.add(p)
            selected_apps.append((disp[:15], p))
        if len(selected_apps) >= 18:
            break

    extra_items = [
        ("folder", PAPIRUS / "places/folder.svg"),
        ("downloads", PAPIRUS / "places/folder-download.svg"),
        ("user-home", PAPIRUS / "places/user-home.svg"),
        ("pdf", PAPIRUS / "mimetypes/application-pdf.svg"),
        ("python", PAPIRUS / "mimetypes/text-x-python.svg"),
        ("image", PAPIRUS / "mimetypes/image-x-generic.svg"),
    ]
    selected_extra = [(lbl, p.resolve()) for lbl, p in extra_items if p.is_file()]

    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        cols = 6
        W, H = 1080, 1210
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
            f'<rect width="{W}" height="{H}" rx="26" fill="#1a1b26"/>',
            f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="25" fill="none" stroke="#292e42" stroke-width="3"/>',
            '<text x="540" y="54" text-anchor="middle" font-family="Sans" font-size="26" font-weight="700" fill="#c0caf5">Step 3 Test — Handcrafted Papercraft vs Auto-Converted Papirus</text>',
            '<text x="540" y="84" text-anchor="middle" font-family="Sans" font-size="14" fill="#787c99">Your actual installed apps + folders + file types, mapped to the 11 Tokyo Night {{ icon_* }} tokens</text>',
            # Tier 1 band
            '<text x="64" y="128" font-family="Sans" font-size="16" font-weight="700" fill="#bb9af7">Tier 1 — Handcrafted reference (Omarchy + diecut)</text>',
            '<rect x="52" y="140" width="976" height="148" rx="18" fill="#13141c" stroke="#292e42" stroke-width="2"/>',
        ]
        for i, (lbl, p) in enumerate(handcrafted):
            tpl = p.read_text(encoding="utf-8")
            b64 = svg_to_b64(diecut.render_template(tpl, tn), 88, tmp, f"hc_{i}")
            x = 88 + i * 158
            parts.append(f'<image x="{x}" y="156" width="88" height="88" href="data:image/png;base64,{b64}"/>')
            parts.append(f'<text x="{x+44}" y="270" text-anchor="middle" font-family="Sans" font-size="13" fill="#a9b1d6">{lbl}</text>')

        # Tier 2 apps (18)
        parts.append('<text x="64" y="330" font-family="Sans" font-size="16" font-weight="700" fill="#7aa2f7">Tier 2 — Auto-converted Papirus (your installed apps — Tokyo Night)</text>')
        for idx, (lbl, p) in enumerate(selected_apps):
            r, c = divmod(idx, cols)
            tpl = convert_svg_to_template(p, title=lbl)
            b64 = svg_to_b64(diecut.render_template(tpl, tn), 84, tmp, f"ap_{idx}")
            x = 88 + c * 158
            y = 350 + r * 144
            safe = lbl.replace("&", "&amp;")
            parts.append(f'<image x="{x}" y="{y}" width="84" height="84" href="data:image/png;base64,{b64}"/>')
            parts.append(f'<text x="{x+42}" y="{y+108}" text-anchor="middle" font-family="Sans" font-size="12" fill="#a9b1d6">{safe}</text>')

        # Places + mimetypes
        parts.append('<line x1="56" y1="792" x2="1024" y2="792" stroke="#292e42" stroke-width="2"/>')
        parts.append('<text x="64" y="828" font-family="Sans" font-size="16" font-weight="700" fill="#7aa2f7">Tier 2 — Auto-converted Papirus (places &amp; mimetypes)</text>')
        for i, (lbl, p) in enumerate(selected_extra):
            tpl = convert_svg_to_template(p, title=lbl)
            b64 = svg_to_b64(diecut.render_template(tpl, tn), 84, tmp, f"ex_{i}")
            x = 88 + i * 158
            parts.append(f'<image x="{x}" y="846" width="84" height="84" href="data:image/png;base64,{b64}"/>')
            parts.append(f'<text x="{x+42}" y="954" text-anchor="middle" font-family="Sans" font-size="12" fill="#a9b1d6">{lbl}</text>')

        # Gruvbox recolor proof strip (6 converted apps + original vs converted hint)
        parts.append('<line x1="56" y1="986" x2="1024" y2="986" stroke="#292e42" stroke-width="2"/>')
        parts.append('<text x="64" y="1022" font-family="Sans" font-size="16" font-weight="700" fill="#ebdbb2">Same auto-converted templates recolored to Gruvbox Dark</text>')
        parts.append('<rect x="52" y="1036" width="976" height="122" rx="18" fill="#282828" stroke="#504945" stroke-width="2"/>')
        sample_gb = selected_apps[:4] + selected_extra[:2]
        for i, (lbl, p) in enumerate(sample_gb):
            tpl = convert_svg_to_template(p, title=lbl)
            b64 = svg_to_b64(diecut.render_template(tpl, gb), 74, tmp, f"gb_{i}")
            x = 92 + i * 158
            safe = lbl.replace("&", "&amp;")
            parts.append(f'<image x="{x}" y="1048" width="74" height="74" href="data:image/png;base64,{b64}"/>')
            parts.append(f'<text x="{x+37}" y="1144" text-anchor="middle" font-family="Sans" font-size="12" fill="#ebdbb2">{safe}</text>')

        parts.append('<text x="540" y="1188" text-anchor="middle" font-family="Sans" font-size="12" fill="#787c99">diecut Step 3 preview • zero AI redraws used in Tier 2</text>')
        parts.append("</svg>\n")

        sheet_svg = tmp / "sheet.svg"
        sheet_svg.write_text("\n".join(parts), encoding="utf-8")
        out_png = ROOT / "preview" / "papirus-test.png"
        out_png.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), str(sheet_svg), "-o", str(out_png)], check=True)
        print(f"Rendered comparison sheet: {out_png} ({len(selected_apps)} apps + {len(selected_extra)} places/mimetypes)")
    return 0


def cmd_all(contexts: list[str]) -> int:
    if not PAPIRUS.is_dir():
        raise SystemExit(
            f"Papirus 64x64 directory not found: {PAPIRUS}\n"
            "Install papirus-icon-theme or pass --papirus-dir /path/to/Papirus."
        )
    links: dict[str, dict[str, str]] = {}
    if MANIFEST_LINKS.is_file():
        links = json.loads(MANIFEST_LINKS.read_text(encoding="utf-8"))

    for ctx in contexts:
        src_dir = (PAPIRUS.parent / "32x32" / "emblems") if ctx == "emblems" else (PAPIRUS / ctx)
        if not src_dir.is_dir():
            print(f"WARN {ctx}: source directory not found ({src_dir}), skipping")
            continue
        out_dir = GEN_DIR / ctx
        out_dir.mkdir(parents=True, exist_ok=True)
        ctx_links: dict[str, str] = {}
        converted = 0
        failed = 0
        for p in sorted(src_dir.glob("*.svg")):
            if p.is_symlink():
                alias_name = p.name[:-4] if p.name.endswith(".svg") else p.name
                raw_target = p.readlink()
                if len(raw_target.parts) == 1:
                    target_name = raw_target.name[:-4] if raw_target.name.endswith(".svg") else raw_target.name
                else:
                    rel = raw_target.as_posix()
                    target_name = rel[:-4] if rel.endswith(".svg") else rel
                ctx_links[alias_name] = target_name
                continue
            try:
                tpl_name = p.name[:-4] if p.name.endswith(".svg") else p.name
                tpl = convert_svg_to_template(p, title=tpl_name)
                (out_dir / f"{tpl_name}.svg.tpl").write_text(tpl, encoding="utf-8")
                converted += 1
            except Exception as exc:
                failed += 1
                print(f"WARN {ctx}/{p.name}: {exc}")
        links[ctx] = ctx_links
        print(f"{ctx}: converted {converted} templates, {len(ctx_links)} symlink aliases, {failed} failed")

    MANIFEST_LINKS.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_LINKS.write_text(json.dumps(links, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert Papirus SVGs into diecut .svg.tpl templates.")
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--pilot", action="store_true", help="Render Step 3 side-by-side comparison sheet")
    g.add_argument("--all", action="store_true", help="Convert full Papirus sets into generated/papercraft/")
    parser.add_argument("--contexts", nargs="+", default=["apps"], choices=["apps", "places", "mimetypes", "devices", "emblems"])
    parser.add_argument("--papirus-dir", type=pathlib.Path, default=None, help="Path to Papirus theme dir (auto-detected if omitted)")
    args = parser.parse_args()
    global PAPIRUS
    PAPIRUS = find_papirus_64(args.papirus_dir)
    if args.pilot:
        return cmd_pilot()
    return cmd_all(args.contexts)


if __name__ == "__main__":
    raise SystemExit(main())
