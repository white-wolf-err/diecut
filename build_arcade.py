#!/usr/bin/env python3
"""Generate crisp, theme-dynamic diecut Arcade pixel-art .svg.tpl templates.

Strategy (sentinel-color token downsampling):
  - Collects templates using the exact same priority order as diecut.py's Papercraft sources.
  - Substitutes the 11 {{ icon_* }} tokens with maximally-separated sentinel RGB colors
    (flattening icon_main->icon_main_end gradients to solid icon_main so gradient blending
    never confuses token identity, while keeping solid icon_main_end shapes intact!).
  - Strips duplicate translucent/offset icon_shadow drops (since Arcade uses a crisp 1px
    pixel outline instead of offset shadows).
  - Renders with rsvg-convert at supersampled resolution, pools into an NxN grid via
    alpha-threshold coverage + majority-vote sentinel token matching (restricted strictly
    to tokens actually present in that SVG).
  - Adds a crisp 1px 4-connected outline in icon_shadow (or icon_edge for dark boxes)
    around non-background silhouettes.
  - Emits compact shape-rendering="crispEdges" SVGs with one merged-row <path> per token
    and matching hairline stroke (zero anti-aliasing seams, 100% diecut.toml dynamic!).

Usage:
  ./build_arcade.py --benchmark   # Render 16/24/32 comparison sheet on 14 diverse icons
  ./build_arcade.py --all         # Convert full Papercraft set -> generated/arcade/
"""

from __future__ import annotations

import argparse
import base64
import collections
import concurrent.futures
import math
import pathlib
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import diecut  # noqa: E402

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")

# 11 maximally-separated sentinel RGB tuples (none close to any other or black background).
SENTINELS: dict[str, tuple[int, int, int]] = {
    "icon_main": (255, 0, 0),
    "icon_main_end": (0, 255, 0),
    "icon_mark": (0, 0, 255),
    "icon_paper": (255, 255, 0),
    "icon_body": (0, 255, 255),
    "icon_edge": (255, 0, 255),
    "icon_ink": (255, 140, 0),
    "icon_shadow": (140, 0, 255),
    "icon_contrast": (0, 140, 255),
    "icon_red": (140, 255, 0),
    "icon_orange": (255, 0, 140),
}
SENTINEL_HEX = {k: f"#{r:02x}{g:02x}{b:02x}" for k, (r, g, b) in SENTINELS.items()}

TOKEN_ORDER = [
    "icon_shadow",
    "icon_edge",
    "icon_body",
    "icon_ink",
    "icon_main",
    "icon_main_end",
    "icon_paper",
    "icon_mark",
    "icon_red",
    "icon_orange",
    "icon_contrast",
]

# Tokens that already look like a dark border (don't double-outline on top of them).
BORDER_LIKE = {"icon_shadow", "icon_edge"}

TOKEN_RE = re.compile(r"\{\{\s*(\w+)\s*\}\}")
GRAD_STOP_RE = re.compile(r'(<linearGradient\b[^>]*>)(.*?)(</linearGradient>)', re.DOTALL | re.IGNORECASE)


def local_tag(el: ET.Element) -> str:
    return el.tag.split("}", 1)[-1] if "}" in el.tag else el.tag


def prepare_sentinel_svg(tpl_text: str) -> tuple[str, list[str]]:
    """Strip offset icon_shadow drops & flatten gradients, then swap tokens to sentinels."""
    # Parse and prune pure drop-shadow duplicates so crisp 1px Arcade outline stays clean.
    # Note: we intentionally keep dark shadow fills on shapes that sit *inside* light icons
    # (like text-x-c++src's dog-ear shadow) while pruning offset duplicate clones.
    def _is_shadow_clone(el: ET.Element) -> bool:
        fill = (el.get("fill") or "").strip()
        stroke = (el.get("stroke") or "").strip()
        if "icon_shadow" not in fill and "icon_shadow" not in stroke:
            return False
        op_s = el.get("opacity")
        tr = el.get("transform") or ""
        tag = local_tag(el)
        if op_s is not None and _safe_float(op_s, 1.0) <= 0.7:
            return True
        if "translate(" in tr and tag in ("use", "path", "rect", "circle", "ellipse", "g"):
            return True
        return False

    try:
        root = ET.fromstring(tpl_text)
        for parent in list(root.iter()):
            for child in list(parent):
                tag = local_tag(child)
                op_s = child.get("opacity")
                if _is_shadow_clone(child):
                    parent.remove(child)
                    continue
                # Drop very faint decorative overlays (opacity <= 0.30) that muddy pixel art
                if op_s is not None and _safe_float(op_s, 1.0) <= 0.30 and tag in ("path", "rect", "circle", "ellipse", "use"):
                    parent.remove(child)
                    continue
                # Drop semi-transparent tint overlays (e.g. owl belly opacity=0.5, Cachy fold opacity=0.45)
                if op_s is not None and 0.30 < _safe_float(op_s, 1.0) < 0.85 and tag in ("path", "ellipse"):
                    parent.remove(child)
                    continue
        cleaned = ET.tostring(root, encoding="unicode")
    except ET.ParseError:
        cleaned = tpl_text

    # Inside <linearGradient>, flatten to the first stop's token (prevents muddy mid-gradient colors).
    def flatten_grad(m: re.Match[str]) -> str:
        head, body, tail = m.group(1), m.group(2), m.group(3)
        toks = TOKEN_RE.findall(body)
        if not toks:
            return m.group(0)
        first = toks[0]
        # Replace every stop-color token inside this gradient with `first`
        new_body = TOKEN_RE.sub(f"{{{{ {first} }}}}", body)
        return head + new_body + tail

    cleaned = GRAD_STOP_RE.sub(flatten_grad, cleaned)

    active_tokens = sorted(set(TOKEN_RE.findall(cleaned)) & set(SENTINELS.keys()))
    if not active_tokens:
        active_tokens = ["icon_main"]

    def repl(m: re.Match[str]) -> str:
        return SENTINEL_HEX.get(m.group(1), "#ff0000")

    return TOKEN_RE.sub(repl, cleaned), active_tokens


def _safe_float(val: str, default: float) -> float:
    try:
        return float(val)
    except ValueError:
        return default


def nearest_token(rgb: tuple[int, int, int], candidates: list[str]) -> str:
    r, g, b = rgb
    best_tok = candidates[0]
    best_d = 10**9
    for tok in candidates:
        sr, sg, sb = SENTINELS[tok]
        d = (r - sr) ** 2 + (g - sg) ** 2 + (b - sb) ** 2
        if d < best_d:
            best_d = d
            best_tok = tok
    return best_tok


def rasterize_pam(svg_text: str, px: int, tmp: pathlib.Path, key: str) -> bytes:
    """Render SVG to raw RGBA bytes (px x px) via rsvg-convert -> magick RGBA."""
    sp = tmp / f"{key}.svg"
    pp = tmp / f"{key}.png"
    sp.write_text(svg_text, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(px), "-h", str(px), str(sp), "-o", str(pp)],
        check=True,
        capture_output=True,
    )
    out = subprocess.run(
        ["magick", str(pp), "-depth", "8", "-alpha", "on", "rgba:-"],
        check=True,
        capture_output=True,
    )
    return out.stdout


def pixelize_template(
    tpl_text: str,
    title: str,
    grid: int,
    tmp: pathlib.Path,
    key: str,
    outline: bool = True,
    alpha_thresh: float = 0.32,
    supersample: int = 4,
    outline_token: str = "icon_shadow",
    pad: int = 0,
) -> str:
    """Convert one Papercraft .svg.tpl into a crisp grid x grid Arcade .svg.tpl."""
    sentinel_svg, active_tokens = prepare_sentinel_svg(tpl_text)
    # Reserve 1px border on all sides for the crisp outline, plus optional inner pad
    # (used on mimetypes so auto-converted sheets match hand-pixeled 26-cell height).
    off = (1 if outline else 0) + pad
    inner = grid - 2 * off
    render_px = inner * supersample
    raw = rasterize_pam(sentinel_svg, render_px, tmp, key)
    expected = render_px * render_px * 4
    if len(raw) != expected:
        raise ValueError(f"{key}: expected {expected} RGBA bytes, got {len(raw)}")

    cells: list[list[str | None]] = [[None for _ in range(grid)] for _ in range(grid)]

    for gy in range(inner):
        for gx in range(inner):
            votes: collections.Counter[str] = collections.Counter()
            alpha_sum = 0.0
            total = supersample * supersample
            for sy in range(supersample):
                py = gy * supersample + sy
                row_base = py * render_px * 4
                for sx in range(supersample):
                    px = gx * supersample + sx
                    idx = row_base + px * 4
                    r, g, b, a = raw[idx], raw[idx + 1], raw[idx + 2], raw[idx + 3]
                    alpha_sum += a / 255.0
                    if a >= 180:
                        votes[nearest_token((r, g, b), active_tokens)] += 1
                    elif a >= 80 and not votes:
                        # Only fall back to soft edge pixels if no solid pixel exists in cell
                        votes[nearest_token((r, g, b), active_tokens)] += 0.25  # type: ignore[assignment]
            coverage = alpha_sum / total
            if coverage >= alpha_thresh and votes:
                # Prefer non-shadow foreground when tied/near-tied so thin bright strokes survive
                if len(votes) > 1 and "icon_shadow" in votes:
                    top_non_sh = max((v for k, v in votes.items() if k != "icon_shadow"), default=0)
                    if top_non_sh >= votes["icon_shadow"] * 0.6:
                        del votes["icon_shadow"]
                cells[gy + off][gx + off] = votes.most_common(1)[0][0]

    # Add crisp 1-pixel 4-neighbor outline around transparent-adjacent foreground pixels.
    # If an ultra-thin icon produced zero cells, retry once with a lower alpha threshold.
    if not any(cells[y][x] is not None for y in range(grid) for x in range(grid)) and alpha_thresh > 0.08:
        return pixelize_template(
            tpl_text,
            title,
            grid,
            tmp,
            key + "_fb",
            outline=outline,
            alpha_thresh=0.08,
            supersample=supersample,
            outline_token=outline_token,
            pad=pad,
        )

    if outline:
        to_outline: list[tuple[int, int]] = []
        for y in range(grid):
            for x in range(grid):
                if cells[y][x] is not None:
                    continue
                hit = False
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < grid and 0 <= nx < grid:
                        nb = cells[ny][nx]
                        if nb is not None and nb not in BORDER_LIKE:
                            hit = True
                            break
                if hit:
                    to_outline.append((y, x))
        for y, x in to_outline:
            cells[y][x] = outline_token

    # Emit crisp 512x512 SVG using exact integer pixel sizes centered inside 512.
    # For grid=32: unit=15, margin=16 -> 16 + 32*15 + 16 = 512 (exact!)
    # For grid=24: unit=20, margin=16 -> 16 + 24*20 + 16 = 512 (exact!)
    # For grid=16: unit=28, margin=32 -> 32 + 16*28 + 32 = 512 (exact!)
    unit = 512 // (grid + 2) if grid not in (16, 24, 32) else {16: 28, 24: 20, 32: 15}[grid]
    margin = (512 - grid * unit) // 2

    buckets: dict[str, list[str]] = {}
    for y in range(grid):
        x = 0
        while x < grid:
            tok = cells[y][x]
            start = x
            while x < grid and cells[y][x] == tok:
                x += 1
            if tok is None:
                continue
            w = (x - start) * unit
            px = margin + start * unit
            py = margin + y * unit
            buckets.setdefault(tok, []).append(f"M{px} {py}h{w}v{unit}h-{w}z")

    safe_title = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512" shape-rendering="crispEdges">',
        f"  <title>{safe_title}</title>",
        f"  <desc>{safe_title} in crisp {grid}x{grid} Arcade pixel art.</desc>",
        f"  <!-- A {grid} by {grid} grid of {unit} unit pixels. Each color is one path of rectangles,",
        "       with a hairline stroke of its own so no seam shows between neighbors. -->",
    ]
    for tok in TOKEN_ORDER:
        if tok in buckets:
            d = "".join(buckets[tok])
            lines.append(f'  <path fill="{{{{ {tok} }}}}" stroke="{{{{ {tok} }}}}" d="{d}"/>')
    # Ensure non-empty fallback? Never needed unless source icon was completely blank.
    lines.append("</svg>\n")
    return "\n".join(lines)


def cmd_benchmark() -> int:
    _, tn = diecut.load_config(ROOT / "diecut.toml")
    pap_sources = diecut.collect_sources("papercraft", include_generated=True)
    # Build quick lookup across all contexts
    all_pap: dict[str, pathlib.Path] = {}
    for ctx in ("apps", "places", "mimetypes", "devices"):
        for k, v in pap_sources.get(ctx, {}).items():
            all_pap.setdefault(k, v)
    # Add aliases target resolution for benchmark convenience
    aliases = diecut.load_aliases()
    for ctx, m in aliases.items():
        for a, t in m.items():
            if a not in all_pap and t in pap_sources.get(ctx, {}):
                all_pap[a] = pap_sources[ctx][t]

    bench_names = [
        ("Alacritty", "Alacritty"),
        ("Ghostty", "com.mitchellh.ghostty"),
        ("kitty", "kitty"),
        ("Brave", "brave-origin"),
        ("LocalSend", "localsend"),
        ("Luciole", "dev.noctalia.luciole"),
        ("Noctalia", "noctalia"),
        ("CachyHello", "org.cachyos.hello"),
        ("Boxes", "org.gnome.Boxes"),
        ("Limine", "LimineSnapperSync"),
        ("Swash", "dev.lemmy.swash"),
        ("qView", "com.interversehq.qView"),
        ("Rust", "text-x-rust"),
        ("C++", "text-x-c++src"),
        ("Forge", "folder-forge"),
        ("Thunderbird", "org.mozilla.Thunderbird"),
    ]

    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)

        def b64_svg(svg_text: str, sz: int, k: str) -> str:
            sp = tmp / f"{k}.svg"
            pp = tmp / f"{k}.png"
            sp.write_text(svg_text, encoding="utf-8")
            subprocess.run(["rsvg-convert", "-w", str(sz), "-h", str(sz), str(sp), "-o", str(pp)], check=True)
            return base64.b64encode(pp.read_bytes()).decode("ascii")

        col_w = 104
        row_h = 84
        W = 180 + len(bench_names) * 0 + 8 * col_w
        # Split 16 icons into 2 blocks of 8 icons for easy inspection!
        W = 164 + 8 * 108
        H = 120 + 2 * (4 * row_h + 36)
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
            f'<rect width="{W}" height="{H}" rx="22" fill="#1a1b26"/>',
            f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="21" fill="none" stroke="#292e42" stroke-width="3"/>',
            f'<text x="{W//2}" y="42" text-anchor="middle" font-family="Sans" font-size="22" font-weight="700" fill="#c0caf5">Arcade Grid Benchmark — Papercraft vs 16×16 vs 24×24 vs 32×32</text>',
            f'<text x="{W//2}" y="68" text-anchor="middle" font-family="Sans" font-size="13" fill="#787c99">Sentinel-color majority-vote downsampling + 1px crisp pixel outline (zero blur, 100% diecut.toml dynamic)</text>',
        ]

        row_specs = [
            ("Papercraft", None),
            ("16×16 (chunky)", 16),
            ("24×24 (retro)", 24),
            ("32×32 (crisp 16-bit)", 32),
        ]

        for block_i, block in enumerate((bench_names[:8], bench_names[8:])):
            by = 94 + block_i * (4 * row_h + 36)
            for ci, (lbl, _) in enumerate(block):
                cx = 164 + ci * 108 + 54
                parts.append(f'<text x="{cx}" y="{by}" text-anchor="middle" font-family="Sans" font-size="12" font-weight="700" fill="#a9b1d6">{lbl}</text>')
            for ri, (rlabel, grid) in enumerate(row_specs):
                ry = by + 12 + ri * row_h
                parts.append(f'<rect x="20" y="{ry}" width="{W-40}" height="{row_h-6}" rx="12" fill="#13141c" stroke="#292e42" stroke-width="1"/>')
                parts.append(f'<text x="34" y="{ry + 44}" font-family="Sans" font-size="12" font-weight="700" fill="{"#bb9af7" if grid == 32 else "#7aa2f7"}">{rlabel}</text>')
                for ci, (lbl, key) in enumerate(block):
                    src = all_pap[key]
                    tpl = src.read_text(encoding="utf-8")
                    if grid is None:
                        svg_out = diecut.render_template(tpl, tn)
                    else:
                        arc_tpl = pixelize_template(tpl, lbl, grid, tmp, f"b{block_i}_{ci}_{grid}", outline=True)
                        svg_out = diecut.render_template(arc_tpl, tn)
                    b = b64_svg(svg_out, 64, f"r{block_i}_{ri}_{ci}")
                    x = 164 + ci * 108 + 22
                    parts.append(f'<image x="{x}" y="{ry+7}" width="64" height="64" href="data:image/png;base64,{b}"/>')

        parts.append("</svg>\n")
        sp = tmp / "bench.svg"
        sp.write_text("\n".join(parts), encoding="utf-8")
        out = ROOT / "preview" / "arcade-grid-compare.png"
        subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), str(sp), "-o", str(out)], check=True)
        print(f"Saved: {out}")
    return 0


def _worker(args_tuple: tuple[str, str, str, int, bool, float, int]) -> tuple[str, str, str | None]:
    ctx, name, src_str, grid, outline, alpha_thresh, supersample = args_tuple
    src = pathlib.Path(src_str)
    out_path = ROOT / "generated" / "arcade" / ctx / f"{name}.svg.tpl"
    try:
        with tempfile.TemporaryDirectory() as td:
            tpl = src.read_text(encoding="utf-8")
            if ctx == "places" and (name.startswith("folder") or name.startswith("user-")):
                # Keep folder emblem contrast aligned on icon_edge across both variants.
                tpl = tpl.replace("{{ icon_ink }}", "{{ icon_edge }}")
            if ctx == "mimetypes" and not outline:
                pad = 2 if grid == 24 else (1 if grid == 32 else 0)
            else:
                pad = 0
            arc_tpl = pixelize_template(
                tpl,
                name,
                grid,
                pathlib.Path(td),
                "ic",
                outline=outline,
                alpha_thresh=alpha_thresh,
                supersample=supersample,
                pad=pad,
            )
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(arc_tpl, encoding="utf-8")
        return ctx, name, None
    except Exception as exc:
        return ctx, name, str(exc)


def cmd_all(
    grid: int,
    outline: bool,
    alpha_thresh: float,
    supersample: int,
    jobs: int,
    contexts: list[str] | None = None,
) -> int:
    pap_sources = diecut.collect_sources("papercraft", include_generated=True)
    allowed = set(contexts) if contexts else None
    tasks: list[tuple[str, str, str, int, bool, float, int]] = []
    for ctx, items in sorted(pap_sources.items()):
        if allowed is not None and ctx not in allowed:
            continue
        for name, src in sorted(items.items()):
            tasks.append((ctx, name, str(src), grid, outline, alpha_thresh, supersample))

    print(f"Converting {len(tasks)} Papercraft templates -> Arcade {grid}x{grid} (outline={outline}, jobs={jobs})...")
    done = failed = 0
    errors: list[str] = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=jobs) as ex:
        for ctx, name, err in ex.map(_worker, tasks, chunksize=24):
            if err:
                failed += 1
                errors.append(f"{ctx}/{name}: {err}")
            else:
                done += 1
            if (done + failed) % 1000 == 0:
                print(f"  progress: {done + failed}/{len(tasks)} ({failed} failed)")
    print(f"Done: {done} Arcade templates generated, {failed} failed.")
    for e in errors[:20]:
        print("  ERR:", e)
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Build diecut Arcade pixel-art templates.")
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--benchmark", action="store_true")
    g.add_argument("--all", action="store_true")
    parser.add_argument("--grid", type=int, default=24, choices=[16, 20, 24, 28, 32])
    parser.add_argument("--outline", action="store_true", help="Add 1px icon_shadow outline (default: borderless)")
    parser.add_argument("--no-outline", action="store_true", help="Deprecated alias (borderless is now the default)")
    parser.add_argument("--alpha-thresh", type=float, default=0.28)
    parser.add_argument("--supersample", type=int, default=4)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--contexts", nargs="+", choices=["apps", "places", "mimetypes", "devices", "emblems"])
    args = parser.parse_args()
    if args.benchmark:
        return cmd_benchmark()
    return cmd_all(args.grid, args.outline and not args.no_outline, args.alpha_thresh, args.supersample, args.jobs, args.contexts)


if __name__ == "__main__":
    raise SystemExit(main())
