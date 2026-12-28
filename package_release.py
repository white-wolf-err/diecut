#!/usr/bin/env python3
"""Package redistributable diecut icon theme archives (.tar.xz) for GitHub Releases."""

from __future__ import annotations

import argparse
import hashlib
import os
import pathlib
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import diecut  # noqa: E402

PRESET_LABELS = {
    "tokyo-night": "Tokyo Night",
    "catppuccin-mocha": "Catppuccin Mocha",
    "nord": "Nord",
    "gruvbox-dark": "Gruvbox Dark",
    "rose-pine": "Rosé Pine",
    "catppuccin-latte": "Catppuccin Latte",
}

PRESET_ORDER = tuple(PRESET_LABELS.keys())


def _build_preset_archive(
    preset_path: pathlib.Path,
    variant: str,
    out_dir: pathlib.Path,
    include_generated: bool,
) -> tuple[pathlib.Path, int, int]:
    slug = preset_path.stem
    label = PRESET_LABELS.get(slug, slug.replace("-", " ").title())
    base_cfg, palette = diecut.load_config(preset_path)
    theme_cfg = diecut.variant_theme_cfg(base_cfg, variant)
    theme_name = f"diecut-{variant}-{slug}"
    variant_label = "Papercraft" if variant == "papercraft" else "Arcade"
    theme_cfg["name"] = theme_name
    theme_cfg["display_name"] = f"diecut {variant_label} ({label})"
    theme_cfg["comment"] = f"diecut {variant_label} icon theme ({label} palette)"

    sources = diecut.collect_sources(variant, include_generated=include_generated)
    for ctx, items in sources.items():
        for name, src in items.items():
            if "sabb4th-omarchy-icons" in src.parts:
                raise RuntimeError(f"Refusing to package unlicensed source: {src}")

    aliases = diecut.load_aliases()
    archive_path = out_dir / f"{theme_name}.tar.xz"

    with tempfile.TemporaryDirectory(prefix=f"{theme_name}.") as td:
        stage_dir = pathlib.Path(td) / theme_name
        stage_dir.mkdir(parents=True, exist_ok=True)
        os.chmod(stage_dir, 0o755)

        contexts = sorted(sources.keys())
        available_by_ctx: dict[str, set[str]] = {}
        rendered_count = 0
        link_count = 0

        for ctx in contexts:
            dest_ctx = stage_dir / "scalable" / ctx
            dest_ctx.mkdir(parents=True, exist_ok=True)
            available: set[str] = set()
            for name, src in sorted(sources[ctx].items()):
                dst = dest_ctx / f"{name}.svg"
                if src.name.endswith(".svg.tpl"):
                    dst.write_text(diecut.render_template(src.read_text(encoding="utf-8"), palette), encoding="utf-8")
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

        for ctx in contexts:
            dest_ctx = stage_dir / "scalable" / ctx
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
                dst_link = dest_ctx / f"{alias}.svg"
                os.symlink(link_target, dst_link)
                link_count += 1

        # Verify zero broken symlinks before archiving.
        for p in stage_dir.rglob("*"):
            if p.is_symlink() and not p.exists():
                raise RuntimeError(f"Broken symlink in {theme_name}: {p} -> {os.readlink(p)}")

        (stage_dir / "index.theme").write_text(diecut.make_index_theme(theme_cfg, contexts), encoding="utf-8")
        for doc in ("LICENSE", "NOTICE.md"):
            src_doc = ROOT / doc
            if not src_doc.is_file():
                raise RuntimeError(f"Missing required redistribution file: {src_doc}")
            dst_doc = stage_dir / doc
            shutil.copy2(src_doc, dst_doc)
            os.chmod(dst_doc, 0o644)

        if shutil.which("gtk-update-icon-cache"):
            subprocess.run(["gtk-update-icon-cache", "-q", "-f", "-t", str(stage_dir)], check=False)

        # Write deterministic .tar.xz with normalized POSIX modes & zeroed ownership.
        entries = sorted(
            [stage_dir, *stage_dir.rglob("*")],
            key=lambda p: p.relative_to(stage_dir.parent).as_posix(),
        )
        with tarfile.open(archive_path, mode="w:xz", preset=6) as tf:
            for p in entries:
                arcname = p.relative_to(stage_dir.parent).as_posix()
                info = tarfile.TarInfo(name=arcname)
                info.uid = 0
                info.gid = 0
                info.uname = ""
                info.gname = ""
                info.mtime = 0
                if p.is_symlink():
                    info.type = tarfile.SYMTYPE
                    info.linkname = os.readlink(p)
                    info.mode = 0o777
                    tf.addfile(info)
                elif p.is_dir():
                    info.type = tarfile.DIRTYPE
                    info.mode = 0o755
                    tf.addfile(info)
                else:
                    data = p.read_bytes()
                    info.type = tarfile.REGTYPE
                    info.mode = 0o644
                    info.size = len(data)
                    tf.addfile(info, fileobj=_bytes_io(data))

    return archive_path, rendered_count, link_count


def _bytes_io(data: bytes):
    import io

    return io.BytesIO(data)


def main() -> int:
    parser = argparse.ArgumentParser(description="Package diecut preset archives (.tar.xz) for release.")
    parser.add_argument("--out-dir", type=pathlib.Path, default=ROOT / "dist" / "releases")
    parser.add_argument("--include-generated", action="store_true", help="Include generated/<variant>/ base icons")
    parser.add_argument("--presets", nargs="*", help="Preset slugs to build (default: all in presets/)")
    parser.add_argument("--variant", default="both", choices=["papercraft", "arcade", "both"])
    args = parser.parse_args()

    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    for stale in out_dir.glob("*.tar.xz"):
        stale.unlink()

    if args.presets:
        preset_paths = [ROOT / "presets" / f"{slug}.toml" for slug in args.presets]
        missing = [p for p in preset_paths if not p.is_file()]
        if missing:
            raise SystemExit(f"Missing preset file(s): {', '.join(str(p) for p in missing)}")
    else:
        available = {p.stem: p for p in (ROOT / "presets").glob("*.toml")}
        ordered = [available[k] for k in PRESET_ORDER if k in available]
        extras = [available[k] for k in sorted(available) if k not in PRESET_ORDER]
        preset_paths = ordered + extras

    variants = ["papercraft", "arcade"] if args.variant == "both" else [args.variant]
    archives: list[pathlib.Path] = []
    for preset_path in preset_paths:
        for variant in variants:
            ap, svgs, links = _build_preset_archive(preset_path, variant, out_dir, args.include_generated)
            archives.append(ap)
            size_mib = ap.stat().st_size / (1024 * 1024)
            print(f"Packaged {ap.name}: {svgs} SVGs + {links} symlinks ({size_mib:.2f} MiB)")

    sums_path = out_dir / "SHA256SUMS.txt"
    lines = []
    for ap in sorted(archives):
        digest = hashlib.sha256(ap.read_bytes()).hexdigest()
        lines.append(f"{digest}  {ap.name}")
    sums_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    total_mib = sum(p.stat().st_size for p in archives) / (1024 * 1024)
    print(f"Wrote {sums_path.name} ({len(archives)} archives, {total_mib:.2f} MiB total).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
