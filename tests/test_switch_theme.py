"""Pure-stdlib unit and temp-HOME integration tests for switch_theme.py."""

from __future__ import annotations

import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import switch_theme  # noqa: E402


def _make_fake_theme(base: pathlib.Path, name: str, inherits: str = "hicolor") -> pathlib.Path:
    tdir = base / name
    (tdir / "scalable" / "apps").mkdir(parents=True, exist_ok=True)
    (tdir / "index.theme").write_text(
        f"[Icon Theme]\nName={name}\nComment=Test theme\n"
        f"Inherits={inherits}\nDirectories=scalable/apps\n\n"
        "[scalable/apps]\nSize=64\nContext=Applications\nType=Scalable\n",
        encoding="utf-8",
    )
    return tdir


class TestConfigParsers(unittest.TestCase):
    def test_update_ini_preserves_comments_other_sections_and_spacing(self) -> None:
        src = (
            "# header comment\n"
            "[Appearance]\n"
            "style = Fusion\n"
            "icon_theme = Papirus-Dark\n"
            "\n"
            "[Fonts]\n"
            "icon_theme = unrelated\n"
        )
        out = switch_theme.update_ini_key(src, "Appearance", "icon_theme", "diecut-arcade")
        self.assertIn("# header comment\n", out)
        self.assertIn("style = Fusion\n", out)
        self.assertIn("icon_theme = diecut-arcade\n", out)
        self.assertIn("[Fonts]\nicon_theme = unrelated\n", out)

    def test_update_ini_adds_missing_section_or_key(self) -> None:
        out = switch_theme.update_ini_key("[Other]\nfoo=bar\n", "Icons", "Theme", "diecut-papercraft")
        self.assertTrue(out.endswith("\n[Icons]\nTheme=diecut-papercraft\n"))

        out2 = switch_theme.update_ini_key("[Icons]\nSize=48", "Icons", "Theme", "diecut-arcade")
        self.assertEqual(out2, "[Icons]\nSize=48\nTheme=diecut-arcade\n")

    def test_gtk2_and_xsettingsd_updaters_ignore_comments(self) -> None:
        gtk2 = '# gtk-icon-theme-name="Old"\ngtk-theme-name="Adwaita"\n'
        updated = switch_theme.update_gtk2_key(gtk2, "diecut-papercraft")
        self.assertIn('# gtk-icon-theme-name="Old"\n', updated)
        self.assertIn('gtk-icon-theme-name="diecut-papercraft"\n', updated)
        updated2 = switch_theme.update_gtk2_key(updated, "diecut-arcade")
        self.assertEqual(updated2.count("diecut-arcade"), 1)
        self.assertNotIn("diecut-papercraft", updated2)

        xsd = '# Net/IconThemeName "Old"\nNet/ThemeName "adw-gtk3"\n'
        xsd_out = switch_theme.update_xsettingsd_key(xsd, "diecut-arcade")
        self.assertIn('# Net/IconThemeName "Old"\n', xsd_out)
        self.assertIn('Net/IconThemeName "diecut-arcade"\n', xsd_out)
        xsd_out2 = switch_theme.update_xsettingsd_key(xsd_out, "diecut-papercraft")
        active_xsd = [ln for ln in xsd_out2.splitlines() if ln.startswith("Net/IconThemeName ")]
        self.assertEqual(active_xsd, ['Net/IconThemeName "diecut-papercraft"'])
        self.assertIn('# Net/IconThemeName "Old"\n', xsd_out2)

    def test_validate_theme_name_rejects_traversal(self) -> None:
        for bad in ("", ".", "..", "../evil", "a/b", "a\\b", "bad\nname"):
            with self.assertRaises(ValueError):
                switch_theme.validate_theme_name(bad)
        self.assertEqual(switch_theme.validate_theme_name("diecut-papercraft-nord"), "diecut-papercraft-nord")


class TestTargetResolution(unittest.TestCase):
    def test_resolve_de_and_exclude(self) -> None:
        t = switch_theme.resolve_targets(None, ["gtk2", "xsettingsd"], "hyprland", include_flatpak=False)
        self.assertEqual(t, ["gnome", "gtk3", "gtk4", "qt5", "qt6"])

        t2 = switch_theme.resolve_targets(["kde,gtk3", "qt6"], ["gtk3"], None, include_flatpak=True)
        self.assertEqual(t2, ["kde", "qt6", "flatpak"])

        with self.assertRaises(ValueError):
            switch_theme.resolve_targets(["bogus"], None, None, include_flatpak=False)

        with self.assertRaises(ValueError):
            switch_theme.resolve_targets(None, None, "nonexistent-de", include_flatpak=False)

    def test_resolve_theme_shorthands_and_preset(self) -> None:
        self.assertEqual(switch_theme.resolve_theme_name("arcade", None, None, {}), "diecut-arcade")
        self.assertEqual(switch_theme.resolve_theme_name(None, "papercraft", "nord", {}), "diecut-papercraft-nord")


class TestSwitchEndToEnd(unittest.TestCase):
    def setUp(self) -> None:
        self._td = tempfile.TemporaryDirectory()
        self.home = pathlib.Path(self._td.name)
        self.cfg = self.home / ".config"
        self.data = self.home / ".local" / "share"
        self.state = self.home / ".local" / "state"
        self.icons = self.data / "icons"
        _make_fake_theme(self.icons, "diecut-papercraft")
        _make_fake_theme(self.icons, "diecut-arcade")
        _make_fake_theme(self.icons, "diecut-papercraft-nord")
        _make_fake_theme(self.icons, "diecut-arcade-nord")

        # Existing DE configs
        (self.cfg / "gtk-3.0").mkdir(parents=True)
        (self.cfg / "gtk-3.0" / "settings.ini").write_text("[Settings]\ngtk-icon-theme-name=Adwaita\n", encoding="utf-8")
        (self.cfg / "gtk-4.0").mkdir(parents=True)
        (self.cfg / "gtk-4.0" / "settings.ini").write_text("[Settings]\ngtk-icon-theme-name=Adwaita\n", encoding="utf-8")
        (self.cfg / "qt6ct").mkdir(parents=True)
        (self.cfg / "qt6ct" / "qt6ct.conf").write_text("[Appearance]\nicon_theme=Papirus-Dark\n", encoding="utf-8")
        (self.cfg / "kdeglobals").write_text("[Icons]\nTheme=breeze\n", encoding="utf-8")
        (self.cfg / "xsettingsd").mkdir(parents=True)
        (self.cfg / "xsettingsd" / "xsettingsd.conf").write_text('Net/ThemeName "adw-gtk3"\n', encoding="utf-8")
        (self.cfg / "lxqt").mkdir(parents=True)
        (self.cfg / "lxqt" / "lxqt.conf").write_text("[General]\nicon_theme=oxygen\n", encoding="utf-8")
        (self.cfg / "lxsession" / "LXDE").mkdir(parents=True)
        (self.cfg / "lxsession" / "LXDE" / "desktop.conf").write_text("[GTK]\nsNet/IconThemeName=Adwaita\n", encoding="utf-8")
        (self.cfg / "libfm").mkdir(parents=True)
        (self.cfg / "libfm" / "libfm.conf").write_text("[config]\nicon_theme=Adwaita\n", encoding="utf-8")

        # Active COSMIC vs saved bundle
        dark = self.cfg / "cosmic" / "com.system76.CosmicTheme.Dark" / "v2"
        dark.mkdir(parents=True)
        (dark / "icon_theme").write_text('"Cosmic"\n', encoding="utf-8")
        bundle = self.cfg / "cosmic" / "com.system76.CosmicThemeBundle.custom.Theme" / "v2"
        bundle.mkdir(parents=True)
        (bundle / "icon_theme").write_text('"KeepMe"\n', encoding="utf-8")

        self.env_patch = mock.patch.dict(
            os.environ,
            {
                "HOME": str(self.home),
                "XDG_CONFIG_HOME": str(self.cfg),
                "XDG_DATA_HOME": str(self.data),
                "XDG_STATE_HOME": str(self.state),
                "XDG_DATA_DIRS": "/nonexistent-sys-dir",
                "XDG_CURRENT_DESKTOP": "KDE",
                "DESKTOP_SESSION": "plasma",
            },
            clear=False,
        )
        self.env_patch.start()
        self.which_patch = mock.patch.object(switch_theme.shutil, "which", return_value=None)
        self.which_patch.start()

    def tearDown(self) -> None:
        self.which_patch.stop()
        self.env_patch.stop()
        self._td.cleanup()

    def test_set_respects_de_scope_cosmic_bundles_toggle_and_restore(self) -> None:
        # 1. KDE-only switch leaves COSMIC and LXQt untouched.
        targets_kde = switch_theme.resolve_targets(None, None, "kde", include_flatpak=False)
        rc, results, snap, _, _ = switch_theme.apply_theme("diecut-papercraft-nord", targets_kde, no_refresh=True)
        self.assertEqual(rc, 0)
        self.assertIsNotNone(snap)
        self.assertEqual(switch_theme.read_ini_key(self.cfg / "kdeglobals", "Icons", "Theme"), "diecut-papercraft-nord")
        self.assertEqual(switch_theme.read_ini_key(self.cfg / "gtk-3.0" / "settings.ini", "Settings", "gtk-icon-theme-name"), "diecut-papercraft-nord")
        self.assertEqual(switch_theme.read_ini_key(self.cfg / "lxqt" / "lxqt.conf", "General", "icon_theme"), "oxygen")
        self.assertEqual(switch_theme.read_cosmic_value(self.cfg / "cosmic" / "com.system76.CosmicTheme.Dark" / "v2" / "icon_theme"), "Cosmic")

        # 2. Switch everywhere detected updates active COSMIC & LXQt/LXDE/xsettingsd, NOT saved bundle.
        all_t = switch_theme.resolve_targets(None, None, None, include_flatpak=False)
        rc, _, snap2, _, _ = switch_theme.apply_theme("diecut-papercraft-nord", all_t, no_refresh=True)
        self.assertEqual(rc, 0)
        self.assertIsNotNone(snap2)
        self.assertEqual(switch_theme.read_cosmic_value(self.cfg / "cosmic" / "com.system76.CosmicTheme.Dark" / "v2" / "icon_theme"), "diecut-papercraft-nord")
        self.assertEqual(switch_theme.read_cosmic_value(self.cfg / "cosmic" / "com.system76.CosmicThemeBundle.custom.Theme" / "v2" / "icon_theme"), "KeepMe")
        self.assertEqual(switch_theme.read_xsettingsd_key(self.cfg / "xsettingsd" / "xsettingsd.conf"), "diecut-papercraft-nord")
        self.assertEqual(switch_theme.read_ini_key(self.cfg / "lxqt" / "lxqt.conf", "General", "icon_theme"), "diecut-papercraft-nord")
        self.assertEqual(switch_theme.read_ini_key(self.cfg / "lxsession" / "LXDE" / "desktop.conf", "GTK", "sNet/IconThemeName"), "diecut-papercraft-nord")
        self.assertEqual(switch_theme.read_ini_key(self.cfg / "libfm" / "libfm.conf", "config", "icon_theme"), "diecut-papercraft-nord")

        # 3. Toggle flips diecut-papercraft-nord -> diecut-arcade-nord preserving preset suffix.
        installed = switch_theme.discover_themes(include_user=True, include_all=True)
        self.assertEqual(switch_theme.detect_toggle_target(installed, all_t), "diecut-arcade-nord")

        # 4. Restore latest puts COSMIC, LXQt, LXDE, and xsettingsd back cleanly.
        rc_r, _ = switch_theme.restore_backup("latest", system=False, dry_run=False, no_refresh=True)
        self.assertEqual(rc_r, 0)
        self.assertEqual(switch_theme.read_cosmic_value(self.cfg / "cosmic" / "com.system76.CosmicTheme.Dark" / "v2" / "icon_theme"), "Cosmic")
        self.assertEqual(switch_theme.read_ini_key(self.cfg / "lxqt" / "lxqt.conf", "General", "icon_theme"), "oxygen")
        self.assertIsNone(switch_theme.read_xsettingsd_key(self.cfg / "xsettingsd" / "xsettingsd.conf"))

        # 5. Path traversal rejected in restore.
        with self.assertRaises(ValueError):
            switch_theme.restore_backup("../../etc", system=False, dry_run=True, no_refresh=True)

    def test_dry_run_does_not_modify_files_or_create_backup(self) -> None:
        all_t = switch_theme.resolve_targets(None, None, None, include_flatpak=False)
        rc, results, snap, _, _ = switch_theme.apply_theme("diecut-arcade", all_t, dry_run=True, no_refresh=True)
        self.assertEqual(rc, 0)
        self.assertIsNone(snap)
        self.assertTrue(any(r.status == "planned" for r in results))
        self.assertEqual(switch_theme.read_ini_key(self.cfg / "kdeglobals", "Icons", "Theme"), "breeze")
        self.assertFalse((self.state / "diecut" / "backups").exists())

    def test_system_mode_rejects_user_only_theme_and_non_root(self) -> None:
        with self.assertRaises(SystemExit):
            switch_theme.apply_theme("diecut-arcade", [], system=True, dry_run=True, no_refresh=True)
        # With --force and --dry-run, succeeds without touching /etc.
        rc, results, snap, _, warnings = switch_theme.apply_theme(
            "diecut-arcade", [], system=True, force=True, dry_run=True, no_refresh=True
        )
        self.assertEqual(rc, 0)
        self.assertIsNone(snap)
        self.assertTrue(any(r.target == "dconf" and r.status == "planned" for r in results))
        self.assertTrue(warnings)

    def test_readonly_symlink_is_skipped_safely(self) -> None:
        target_ro = self.home / "readonly.ini"
        target_ro.write_text("[Settings]\ngtk-icon-theme-name=Old\n", encoding="utf-8")
        os.chmod(target_ro, 0o444)
        link = self.cfg / "gtk-3.0" / "settings.ini"
        link.unlink()
        link.symlink_to(target_ro)
        # Simulate non-root read-only check explicitly (in case tests run as root).
        with mock.patch.object(switch_theme.os, "access", return_value=False):
            actual, note = switch_theme.resolve_writable_path(link, allow_create=False)
        self.assertIsNone(actual)
        self.assertIn("read-only symlink", note or "")


if __name__ == "__main__":
    unittest.main()
