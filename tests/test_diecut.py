"""Pure-stdlib unit tests for diecut palette derivation, linting, building, and packaging."""

from __future__ import annotations

import hashlib
import io
import os
import pathlib
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import diecut  # noqa: E402
import package_release  # noqa: E402


class TestPaletteAndTemplates(unittest.TestCase):
    def test_tokyo_night_defaults_when_no_config(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            missing = pathlib.Path(td) / "absent.toml"
            cfg, pal = diecut.load_config(missing)
        self.assertEqual(cfg["name"], "diecut-papercraft")
        self.assertEqual(pal, diecut.DEFAULT_TOKYO_NIGHT)

    def test_light_mode_offsets_icon_paper_from_background(self) -> None:
        cfg, pal = diecut.load_config(ROOT / "presets" / "catppuccin-latte.toml")
        self.assertIn("Papirus-Light", cfg["inherits"])
        # icon_paper should be darkened 14% from #eff1f5 toward #4c4f69, not equal to #eff1f5.
        self.assertNotEqual(pal["icon_paper"], "#eff1f5")
        self.assertEqual(pal["icon_paper"], diecut._mix("#eff1f5", "#4c4f69", 0.14))
        self.assertEqual(pal["icon_contrast"], "#4c4f69")

    def test_direct_icon_override_wins_and_invalid_hex_exits(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = pathlib.Path(td) / "custom.toml"
            p.write_text(
                '[palette]\nmode="dark"\nbackground="#101010"\nforeground="#eeeeee"\n'
                'accent="#3366ff"\nicon_paper="#abcdef"\n',
                encoding="utf-8",
            )
            _, pal = diecut.load_config(p)
            self.assertEqual(pal["icon_paper"], "#abcdef")

            bad = pathlib.Path(td) / "bad.toml"
            bad.write_text('[palette]\nicon_main="not-a-hex"\n', encoding="utf-8")
            with self.assertRaises(SystemExit):
                diecut.load_config(bad)

    def test_render_template_replaces_and_rejects_unknown_token(self) -> None:
        rendered = diecut.render_template('<rect fill="{{ icon_main }}"/>', diecut.DEFAULT_TOKYO_NIGHT)
        self.assertEqual(rendered, '<rect fill="#7aa2f7"/>')
        with self.assertRaises(ValueError):
            diecut.render_template('<rect fill="{{ nope }}"/>', diecut.DEFAULT_TOKYO_NIGHT)

    def test_lint_catches_hex_literals_but_ignores_id_refs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            apps = root / "icons" / "papercraft" / "apps"
            apps.mkdir(parents=True)
            # Valid SVG with an XML id that starts with 6 hex digits (#b24bcEG6b5)
            (apps / "ok.svg.tpl").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
                '<defs><path id="b24bcEG6b5" d="M0 0h1v1z"/></defs>'
                '<use xlink:href="#b24bcEG6b5" fill="{{ icon_main }}"/></svg>',
                encoding="utf-8",
            )
            with mock.patch.object(diecut, "ROOT", root):
                rc = diecut.cmd_lint(mock.Mock(variant="papercraft", include_generated=False))
            self.assertEqual(rc, 0)

            (apps / "bad.svg.tpl").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg"><rect fill="#ff00aa"/></svg>',
                encoding="utf-8",
            )
            with mock.patch.object(diecut, "ROOT", root):
                rc = diecut.cmd_lint(mock.Mock(variant="papercraft", include_generated=False))
            self.assertEqual(rc, 1)


class TestBuildAndSymlinks(unittest.TestCase):
    def test_collect_sources_never_reads_sabb4th_and_icons_override_generated(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            sabb = root / "reference" / "sabb4th-omarchy-icons" / "papercraft"
            gen = root / "generated" / "papercraft" / "apps"
            hand = root / "icons" / "papercraft" / "apps"
            for d in (sabb, gen, hand):
                d.mkdir(parents=True)
            (sabb / "evil.svg.tpl").write_text("<svg/>", encoding="utf-8")
            (gen / "foo.svg.tpl").write_text("<svg>gen</svg>", encoding="utf-8")
            (hand / "foo.svg.tpl").write_text("<svg>hand</svg>", encoding="utf-8")
            with mock.patch.object(diecut, "ROOT", root):
                sources = diecut.collect_sources("papercraft", include_generated=True, use_reference=True)
            self.assertNotIn("evil", sources["apps"])
            self.assertEqual(sources["apps"]["foo"], hand / "foo.svg.tpl")

    def test_build_resolves_cross_context_chained_symlinks_and_0755_mode(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "icons" / "papercraft" / "apps").mkdir(parents=True)
            (root / "icons" / "papercraft" / "mimetypes").mkdir(parents=True)
            (root / "manifests").mkdir(parents=True)
            (root / "icons" / "papercraft" / "apps" / "ark.svg.tpl").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg"><rect fill="{{ icon_main }}"/></svg>',
                encoding="utf-8",
            )
            (root / "icons" / "papercraft" / "mimetypes" / "doc.svg.tpl").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg"><rect fill="{{ icon_paper }}"/></svg>',
                encoding="utf-8",
            )
            (root / "manifests" / "aliases.toml").write_text(
                '[mimetypes]\n"application-zip" = "pkg-archive"\n'
                '"pkg-archive" = "../apps/ark"\n'
                '"cycle-a" = "cycle-b"\n'
                '"cycle-b" = "cycle-a"\n',
                encoding="utf-8",
            )
            out_dir = root / "dist" / "diecut-papercraft"
            args = mock.Mock(output=out_dir, variant="papercraft", force=True, include_generated=False, cache=False)
            with mock.patch.object(diecut, "ROOT", root):
                rc = diecut._build_one("papercraft", {"name": "diecut-papercraft", "display_name": "diecut Papercraft", "comment": "test", "inherits": ["hicolor"]}, diecut.DEFAULT_TOKYO_NIGHT, args)
            self.assertEqual(rc, 0)
            self.assertEqual(oct(out_dir.stat().st_mode & 0o777), "0o755")
            zip_link = out_dir / "scalable" / "mimetypes" / "application-zip.svg"
            self.assertTrue(zip_link.is_symlink())
            self.assertEqual(os.readlink(zip_link), "../apps/ark.svg")
            self.assertTrue(zip_link.exists())
            self.assertFalse((out_dir / "scalable" / "mimetypes" / "cycle-a.svg").exists())

    def test_package_release_produces_clean_tar_xz(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_dir = pathlib.Path(td) / "releases"
            out_dir.mkdir()
            ap, svgs, links = package_release._build_preset_archive(
                ROOT / "presets" / "nord.toml", "arcade", out_dir, include_generated=False
            )
            self.assertGreater(svgs, 0)
            self.assertTrue(ap.is_file())
            with tarfile.open(ap, "r:xz") as tf:
                names = set(tf.getnames())
                root_info = tf.getmember("diecut-arcade-nord")
                self.assertEqual(root_info.mode, 0o755)
                self.assertIn("diecut-arcade-nord/index.theme", names)
                self.assertIn("diecut-arcade-nord/LICENSE", names)
                self.assertIn("diecut-arcade-nord/NOTICE.md", names)
                self.assertNotIn("diecut-arcade-nord/.diecut-hash", names)
                # Ensure archive digest computes cleanly
                self.assertEqual(len(hashlib.sha256(ap.read_bytes()).hexdigest()), 64)
            self.assertGreaterEqual(links, 0)


if __name__ == "__main__":
    unittest.main()
