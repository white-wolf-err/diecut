#!/usr/bin/env python3
"""Generate 5 fictional Arcade 16x16 icons, lint all 10 templates, and render a contact sheet."""

from __future__ import annotations

import pathlib
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent
PAPERCRAFT_DIR = ROOT / "papercraft"
ARCADE_DIR = ROOT / "arcade"

TOKENS = {
    ".": None,
    "S": "icon_shadow",
    "E": "icon_edge",
    "B": "icon_body",
    "I": "icon_ink",
    "M": "icon_main",
    "L": "icon_main_end",
    "K": "icon_mark",
    "P": "icon_paper",
    "C": "icon_contrast",
}

PALETTES = {
    "Tokyo Night": {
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
    },
    "Gruvbox Dark": {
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
    },
}

# Hand-placed 16x16 Arcade pixel grids (each string must be exactly 16 chars, 16 rows).
ARCADE_SPECS = {
    "kestrel": (
        "Kestrel",
        "Kestrel's swept bird mark in 16x16 pixels with paper forewing and dark outline.",
        [
            "................",
            "..SSSS..........",
            ".SKKKKS...SSS...",
            ".SKKKKSS.SLMLSS.",
            "..SKKKKSLLMMCMSS",
            "...SKKKLMMMMMPMS",
            "...SKKSLPPMMMSS.",
            "...SSLSPPPMMMS..",
            "..SLPPPPPPPMMS..",
            ".SLPPPPPPPMMS...",
            "SLPPPPPPPMMS....",
            "SSPPPPPPMMS.....",
            ".SSPPPPMMS......",
            "...SSSSSS.......",
            "................",
            "................",
        ],
    ),
    "kiln": (
        "Kiln",
        "Kiln's rounded terminal window with a blue arch and glowing flame core in pixels.",
        [
            ".EEEEEEEEEEEEEE.",
            "EBBBBBBBBBBBBBBE",
            "EBBBBLLLLLLBBBBE",
            "EBBBLLMMMMLLBBBE",
            "EBBBLMBBBBMLBBBE",
            "EBBBLMBKKBMLBBBE",
            "EBBBLMBKKBMLBBBE",
            "EBBBLMKPPKMLBBBE",
            "EBBBLMKPPKMLBBBE",
            "EBBBLMKPPKMLBBBE",
            "EBBBLMBKKBMLBBBE",
            "EBBBMMSSSSMMBBBE",
            "EBBIIIIIIIIIIBBE",
            "EBBBBBBBBBBBBBBE",
            ".EEEEEEEEEEEEEE.",
            "................",
        ],
    ),
    "pocketmap": (
        "PocketMap",
        "PocketMap's three-panel folded map and floating location pin in 16x16 pixels.",
        [
            ".....SSSSSS.....",
            "....SKKKKKKS....",
            "...SKKSSSSKKS...",
            "...SKKSCCSKKS...",
            "...SKKSSSSKKS...",
            "....SKKKKKKS....",
            "..SS.SKKKKS.SS..",
            ".SPPS.SKKS.SMMS.",
            "SPPPPS.SS.SMMMLS",
            "SPPPMPBBBBSPPMLS",
            "SPPMPBBPPBPPMMMS",
            "SPPPSBPPPBBMMMMS",
            "SPPPSBBBBBBMMMMS",
            ".SSSSSBBBBSSSSS.",
            "......SSSS......",
            "................",
        ],
    ),
    "cassette": (
        "Cassette",
        "Cassette's retro tape shell with paper label, twin reels, and bottom gate in pixels.",
        [
            "................",
            ".SSSSSSSSSSSSSS.",
            "SLLLLLLLLLLLLLLS",
            "SLPPPPPPPPPPPPLS",
            "SLKKKKKKKKKKKKLS",
            "SLPBBBBBBBBBBPLS",
            "SLPBCPBIIBPBCPLS",
            "SLPBPPBBBBPPBPLS",
            "SLPBBBBBBBBBBPLS",
            "SLPPPPPPPPPPPPLS",
            "SMMSBBBBBBBBSMMS",
            "SMMSBISEESIBSMMS",
            "SMMSBBBBBBBBSMMS",
            ".SSSSSSSSSSSSSS.",
            "................",
            "................",
        ],
    ),
    "moth": (
        "Moth",
        "Moth's symmetric luna moth in 16x16 pixels with eyespots and pale body.",
        [
            "................",
            "..SKK......KKS..",
            "...SK.SSSS.KS...",
            ".SSSLLSPPPSLLSSS",
            "SLMLMLPPPPPLMLMS",
            "SLMCPMMPPMMPMCMS",
            "SLMMMPPPPPPMMMMS",
            ".SMMMMPPPPMMMMS.",
            "..SSKKPPPPKKSS..",
            ".SKKKKPPPPKKKKS.",
            ".SKKKKPPPPKKKKS.",
            "..SKKKSPPSKKKS..",
            "...SKK.SS.KKS...",
            "...SKK....KKS...",
            "....SS....SS....",
            "................",
        ],
    ),
}


def build_arcade_svg(name: str, title: str, desc: str, grid: list[str]) -> str:
    if len(grid) != 16:
        raise ValueError(f"{name}: expected 16 rows, got {len(grid)}")
    buckets: dict[str, list[str]] = {}
    for r, row in enumerate(grid):
        if len(row) != 16:
            raise ValueError(f"{name} row {r}: expected 16 cols, got {len(row)}: {row!r}")
        c = 0
        while c < 16:
            ch = row[c]
            if ch not in TOKENS:
                raise ValueError(f"{name} row {r} col {c}: unknown char {ch!r}")
            tok = TOKENS[ch]
            start = c
            while c < 16 and row[c] == ch:
                c += 1
            if tok is None:
                continue
            w = (c - start) * 28
            x = 32 + start * 28
            y = 32 + r * 28
            buckets.setdefault(tok, []).append(f"M{x} {y}h{w}v28h-{w}z")

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512" shape-rendering="crispEdges">',
        f"  <title>{title}</title>",
        f"  <desc>{desc}</desc>",
        "  <!-- A 16 by 16 grid of 28 unit pixels. Each color is one path of rectangles,",
        "       with a hairline stroke of its own so no seam shows between neighbors. -->",
    ]
    order = [
        "icon_shadow",
        "icon_edge",
        "icon_body",
        "icon_ink",
        "icon_main",
        "icon_main_end",
        "icon_paper",
        "icon_mark",
        "icon_contrast",
    ]
    for tok in order:
        if tok in buckets:
            d = "".join(buckets[tok])
            lines.append(f'  <path fill="{{{{ {tok} }}}}" stroke="{{{{ {tok} }}}}" d="{d}"/>')
    lines.append("</svg>\n")
    return "\n".join(lines)


def render_tpl(tpl: str, palette: dict[str, str]) -> str:
    def repl(m: re.Match[str]) -> str:
        key = m.group(1)
        if key not in palette:
            raise KeyError(f"Unknown token: {key}")
        return palette[key]

    return re.sub(r"\{\{\s*(\w+)\s*\}\}", repl, tpl)


def lint_template(path: pathlib.Path) -> None:
    txt = path.read_text(encoding="utf-8")
    if re.search(r"#[0-9a-fA-F]{3,8}\b", txt):
        # Ignore fragment href="#id"
        bad = [m.group(0) for m in re.finditer(r'(?<!href=")#[0-9a-fA-F]{3,8}\b', txt)]
        # Exclude "#body" etc. (already won't match hex-only ids unless hex name)
        if bad:
            raise ValueError(f"{path}: hardcoded hex color(s): {bad}")
    for forbidden in ("<filter", "<mask", "<clipPath", "<style"):
        if forbidden in txt:
            raise ValueError(f"{path}: forbidden element {forbidden}")
    # Verify XML parses after dummy substitution
    ET.fromstring(render_tpl(txt, PALETTES["Tokyo Night"]))


def svg_to_png_b64(svg_text: str, size: int, tmp: pathlib.Path, name: str) -> str:
    import base64

    svg_path = tmp / f"{name}.svg"
    png_path = tmp / f"{name}.png"
    svg_path.write_text(svg_text, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(size), "-h", str(size), str(svg_path), "-o", str(png_path)],
        check=True,
    )
    return base64.b64encode(png_path.read_bytes()).decode("ascii")


def main() -> None:
    ARCADE_DIR.mkdir(parents=True, exist_ok=True)
    names = ["kestrel", "kiln", "pocketmap", "cassette", "moth"]
    labels = {
        "kestrel": "Kestrel (bare mark)",
        "kiln": "Kiln (terminal card)",
        "pocketmap": "PocketMap (layered)",
        "cassette": "Cassette (tile/object)",
        "moth": "Moth (mascot)",
    }

    for n in names:
        title, desc, grid = ARCADE_SPECS[n]
        (ARCADE_DIR / f"{n}.svg.tpl").write_text(build_arcade_svg(n, title, desc, grid), encoding="utf-8")

    for style_dir in (PAPERCRAFT_DIR, ARCADE_DIR):
        for n in names:
            lint_template(style_dir / f"{n}.svg.tpl")
    print("Lint OK: 10 templates validated (zero hardcoded hexes, Qt-safe XML).")

    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        tn = PALETTES["Tokyo Night"]
        gb = PALETTES["Gruvbox Dark"]

        # Build showcase card SVG
        W, H = 1040, 1365
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
            '<defs>',
            '  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">',
            '    <stop offset="0%" stop-color="#1a1b26"/>',
            '    <stop offset="100%" stop-color="#13141c"/>',
            '  </linearGradient>',
            '</defs>',
            f'<rect width="{W}" height="{H}" rx="28" fill="url(#bg)"/>',
            f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="27" fill="none" stroke="#292e42" stroke-width="3"/>',
            # Header
            '<text x="520" y="64" text-anchor="middle" font-family="Sans" font-size="30" font-weight="700" fill="#c0caf5">diecut — 5 Fictional App Pilot Icons</text>',
            '<text x="520" y="96" text-anchor="middle" font-family="Sans" font-size="16" fill="#787c99">Tokyo Night default tokens (Papercraft vs Arcade 16×16) + live Gruvbox recolor check</text>',
            # Column titles
            '<text x="300" y="148" text-anchor="middle" font-family="Sans" font-size="22" font-weight="700" fill="#7aa2f7">Papercraft</text>',
            '<text x="740" y="148" text-anchor="middle" font-family="Sans" font-size="22" font-weight="700" fill="#bb9af7">Arcade (16×16)</text>',
            '<line x1="520" y1="126" x2="520" y2="950" stroke="#292e42" stroke-width="2"/>',
            '<line x1="56" y1="166" x2="984" y2="166" stroke="#292e42" stroke-width="2"/>',
        ]

        # Main 5 rows (Tokyo Night)
        for i, n in enumerate(names):
            y_top = 186 + i * 154
            pc_tpl = (PAPERCRAFT_DIR / f"{n}.svg.tpl").read_text(encoding="utf-8")
            ar_tpl = (ARCADE_DIR / f"{n}.svg.tpl").read_text(encoding="utf-8")
            pc_b64 = svg_to_png_b64(render_tpl(pc_tpl, tn), 120, tmp, f"tn_pc_{n}")
            ar_b64 = svg_to_png_b64(render_tpl(ar_tpl, tn), 120, tmp, f"tn_ar_{n}")
            parts.append(f'<image x="240" y="{y_top}" width="120" height="120" href="data:image/png;base64,{pc_b64}"/>')
            parts.append(f'<image x="680" y="{y_top}" width="120" height="120" href="data:image/png;base64,{ar_b64}"/>')
            parts.append(f'<text x="300" y="{y_top+142}" text-anchor="middle" font-family="Sans" font-size="14" fill="#a9b1d6">{labels[n]}</text>')
            parts.append(f'<text x="740" y="{y_top+142}" text-anchor="middle" font-family="Sans" font-size="14" fill="#a9b1d6">{labels[n]}</text>')

        # Light-bg + Gruvbox recolor verification strip
        parts.append('<line x1="56" y1="974" x2="984" y2="974" stroke="#292e42" stroke-width="2"/>')
        parts.append('<text x="275" y="1008" text-anchor="middle" font-family="Sans" font-size="16" font-weight="700" fill="#a9b1d6">Light Background Check (Tokyo Night)</text>')
        parts.append('<rect x="56" y="1024" width="440" height="130" rx="18" fill="#e8eaf6"/>')
        parts.append('<text x="764" y="1008" text-anchor="middle" font-family="Sans" font-size="16" font-weight="700" fill="#ebdbb2">Recolor Check (Gruvbox Dark — same .svg.tpl)</text>')
        parts.append('<rect x="544" y="1024" width="440" height="130" rx="18" fill="#282828" stroke="#504945" stroke-width="2"/>')

        for i, n in enumerate(names):
            pc_tpl = (PAPERCRAFT_DIR / f"{n}.svg.tpl").read_text(encoding="utf-8")
            ar_tpl = (ARCADE_DIR / f"{n}.svg.tpl").read_text(encoding="utf-8")
            tn_sm = svg_to_png_b64(render_tpl(pc_tpl, tn), 72, tmp, f"light_pc_{n}")
            gb_pc = svg_to_png_b64(render_tpl(pc_tpl, gb), 60, tmp, f"gb_pc_{n}")
            gb_ar = svg_to_png_b64(render_tpl(ar_tpl, gb), 38, tmp, f"gb_ar_{n}")
            lx = 76 + i * 82
            gx = 568 + i * 82
            parts.append(f'<image x="{lx}" y="1053" width="72" height="72" href="data:image/png;base64,{tn_sm}"/>')
            parts.append(f'<image x="{gx}" y="1038" width="60" height="60" href="data:image/png;base64,{gb_pc}"/>')
            parts.append(f'<image x="{gx+11}" y="1104" width="38" height="38" href="data:image/png;base64,{gb_ar}"/>')

        # 32px & 48px dock-size legibility strip
        parts.append('<text x="520" y="1190" text-anchor="middle" font-family="Sans" font-size="15" font-weight="700" fill="#787c99">Dock-size legibility (48px &amp; 32px)</text>')
        for i, n in enumerate(names):
            pc_tpl = (PAPERCRAFT_DIR / f"{n}.svg.tpl").read_text(encoding="utf-8")
            ar_tpl = (ARCADE_DIR / f"{n}.svg.tpl").read_text(encoding="utf-8")
            p48 = svg_to_png_b64(render_tpl(pc_tpl, tn), 48, tmp, f"d48_p_{n}")
            a48 = svg_to_png_b64(render_tpl(ar_tpl, tn), 48, tmp, f"d48_a_{n}")
            p32 = svg_to_png_b64(render_tpl(pc_tpl, tn), 32, tmp, f"d32_p_{n}")
            a32 = svg_to_png_b64(render_tpl(ar_tpl, tn), 32, tmp, f"d32_a_{n}")
            bx = 104 + i * 176
            parts.append(f'<image x="{bx}" y="1208" width="48" height="48" href="data:image/png;base64,{p48}"/>')
            parts.append(f'<image x="{bx+56}" y="1208" width="48" height="48" href="data:image/png;base64,{a48}"/>')
            parts.append(f'<image x="{bx+8}" y="1264" width="32" height="32" href="data:image/png;base64,{p32}"/>')
            parts.append(f'<image x="{bx+64}" y="1264" width="32" height="32" href="data:image/png;base64,{a32}"/>')

        # Palette swatches footer (separate clean row)
        parts.append('<text x="56" y="1334" font-family="Sans" font-size="13" fill="#787c99">diecut pilot • Tokyo Night default tokens:</text>')
        swatches = [tn["icon_shadow"], tn["icon_edge"], tn["icon_main"], tn["icon_main_end"], tn["icon_paper"], tn["icon_mark"]]
        for i, col in enumerate(swatches):
            parts.append(f'<rect x="{352+i*28}" y="1319" width="20" height="20" rx="5" fill="{col}" stroke="#414868" stroke-width="1"/>')

        parts.append("</svg>\n")
        sheet_svg = tmp / "sheet.svg"
        sheet_svg.write_text("\n".join(parts), encoding="utf-8")
        out_png = ROOT / "preview.png"
        subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), str(sheet_svg), "-o", str(out_png)], check=True)
        print(f"Rendered contact sheet: {out_png}")


if __name__ == "__main__":
    main()
