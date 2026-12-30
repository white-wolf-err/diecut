# Guides

Task-focused recipes. Each guide assumes you have completed the [Quick start](../README.md#quick-start) and links to [How it works](../README.md#how-it-works) and [Reference](reference.md) instead of repeating concepts or flag tables.

---

## Switch active icon theme across desktops (or roll back)

**End result:** consistent active icon theme across GTK, Qt, KDE, GNOME, COSMIC, XFCE, Cinnamon, MATE, LXQt, LXDE, `xsettingsd`, and optionally Flatpak or system-wide `/etc` defaults — with instant rollback.

**Assumes:** [`switch_theme.py`](reference.md#switch_themepy).

1. Check what every detected desktop config currently uses.

   ```bash
   ./switch_theme.py status
   ```

2. List installed `diecut` themes (including any preset release archives extracted into `~/.local/share/icons/`).

   ```bash
   ./switch_theme.py list
   ```

3. Switch everywhere detected, restrict to one DE/toolkit, or preview first with `--dry-run`.

   ```bash
   ./switch_theme.py diecut-arcade --dry-run
   ./switch_theme.py diecut-arcade --flatpak
   ./switch_theme.py set papercraft --de kde
   ./switch_theme.py set diecut-papercraft-nord --exclude cosmic
   ./switch_theme.py toggle
   ```

4. For system-wide defaults across users, install the theme into `/usr/share/icons/` first, then run with `sudo`.

   ```bash
   sudo ./install.sh --yes --copy --install-dir /usr/share/icons
   sudo ./switch_theme.py set diecut-papercraft --system
   ```

5. Undo any switch from the automatic snapshot history.

   ```bash
   ./switch_theme.py backups
   ./switch_theme.py restore latest
   ```

*(Read-only config symlinks such as NixOS/Home Manager `/nix/store` links are skipped safely instead of being overwritten.)*

---

## Switch palettes with a preset

**End result:** both themes rebuilt with one of the 6 shipped [presets](../README.md#palette).

**Assumes:** [Palette](../README.md#palette), [Variant](../README.md#variant).

1. Inspect the resolved tokens for a preset with [`palette`](reference.md#palette).

   ```bash
   ./diecut.py --config presets/nord.toml palette
   ```

2. Rebuild both variants and refresh the icon cache with [`build`](reference.md#build).

   ```bash
   ./diecut.py --config presets/nord.toml build --variant both --include-generated --cache
   ```

   *(Omit `--include-generated` if you have not generated `generated/` yet.)*

3. Refresh GTK4 apps if they cache icons separately.

   ```bash
   command -v gtk4-update-icon-cache >/dev/null && \
     gtk4-update-icon-cache -f -t ~/.local/share/icons/diecut-papercraft && \
     gtk4-update-icon-cache -f -t ~/.local/share/icons/diecut-arcade
   ```

Available presets in [`presets/`](../presets/): `tokyo-night.toml`, `catppuccin-mocha.toml`, `nord.toml`, `gruvbox-dark.toml`, `rose-pine.toml`, `catppuccin-latte.toml`.

---

## Write a custom `diecut.toml`

**End result:** a personal palette picked up automatically by [`diecut.py`](reference.md#diecutpy) without passing `--config`.

**Assumes:** [Palette](../README.md#palette), [`diecut.toml`](reference.md#diecuttoml).

1. Create `~/.config/diecut/diecut.toml` using base semantic keys (or copy any file from [`presets/`](../presets/)).

   ```toml
   [theme]
   name = "diecut-papercraft"
   display_name = "diecut Papercraft"
   inherits = ["Papirus-Dark", "Adwaita", "hicolor"]

   [palette]
   mode = "dark"
   background = "#1e1e2e"
   darker_background = "#11111b"
   foreground = "#a6adc8"
   bright_foreground = "#cdd6f4"
   dark_foreground = "#6c7086"
   muted = "#45475a"
   accent = "#89b4fa"
   magenta = "#cba6f7"
   red = "#f38ba8"
   orange = "#fab387"
   ```

2. Verify the derived values with [`palette`](reference.md#palette).

   ```bash
   ./diecut.py palette
   ```

3. For light themes (`mode = "light"`), override `icon_paper` explicitly if outer paper silhouettes blend too softly into light panels.

4. Rebuild with [`build`](reference.md#build).

   ```bash
   ./diecut.py build --variant both --cache
   ```

---

## Add a custom app icon

**End result:** a new themed icon in both `papercraft` and `arcade` with zero hardcoded colors.

**Assumes:** [Template](../README.md#template), [Source layer](../README.md#source-layer), [DESIGN.md](../DESIGN.md).

1. Find the exact `Icon=` key from the app's `.desktop` file.

   ```bash
   grep -h '^Icon=' /usr/share/applications/*.desktop ~/.local/share/applications/*.desktop 2>/dev/null | sort -u
   ```

2. Inspect the app's real upstream SVG or PNG under `/usr/share/icons/`, `/usr/share/pixmaps/`, or Flatpak exports so the geometry stays faithful to the real logo.
3. Author matching templates using only the 11 [color tokens](reference.md#color-tokens):
   - `icons/papercraft/apps/<icon-key>.svg.tpl` (follow [Papercraft style spec](../DESIGN.md#2-papercraft-style-spec)).
   - `icons/arcade/apps/<icon-key>.svg.tpl` (borderless `24×24` `20`-unit grid, or `32×32` for fine monograms/emblems; follow [Arcade style spec](../DESIGN.md#3-arcade-style-spec)).
4. Add alternate icon names (if the app ships more than one `Icon=` key) to [`manifests/aliases.toml`](reference.md#aliases).
5. Validate with [`lint`](reference.md#lint) and rebuild with [`build`](reference.md#build).

   ```bash
   ./diecut.py lint --variant both --include-generated
   ./diecut.py build --variant both --include-generated --cache
   ```

6. Render the output on both a dark surface (`#242636`) and a light surface (`#e8eaf6`) with `rsvg-convert` before keeping it.

---

## Assign custom folder icons in Luciole and Nautilus

**End result:** custom-named folders (such as `~/Forge` or `~/git-repos`) display themed emblems in both Luciole/Dolphin and Nautilus.

**Assumes:** [Alias](../README.md#alias).

Freedesktop themes automatically match standard XDG folders (`Desktop`, `Documents`, `Downloads`, `Pictures`, `Public`, `Videos`). Non-standard folder names require per-folder metadata: Luciole/Dolphin read `.directory`, while Nautilus reads GVfs `metadata::custom-icon-name`.

1. Write `.directory` inside the target folder.

   ```ini
   [Desktop Entry]
   Icon=folder-forge
   ```

2. Sync GVfs metadata so Nautilus displays the same icon.

   ```bash
   gio set ~/Forge metadata::custom-icon-name folder-forge
   ```

3. For directories whose names contain `git` as a separated word token, preview and tag them with [`tag_git_folders.py`](reference.md#tag_git_folderspy).

   ```bash
   ./tag_git_folders.py --dry-run ~/Projects
   ./tag_git_folders.py ~/Projects
   ```

---

## Generate the full Papirus and Arcade base sets

**End result:** 6,100+ dynamic templates under `generated/papercraft/` and `generated/arcade/`, keeping `icons/` overrides at highest priority.

**Assumes:** [Source layer](../README.md#source-layer), [`convert_papirus.py`](reference.md#convert_papiruspy), [`build_arcade.py`](reference.md#build_arcadepy).

1. Ensure `rsvg-convert` is installed and `papirus-icon-theme` is available (auto-detected in `~/.local/share/icons/Papirus` or `/usr/share/icons/Papirus`, or pass `--papirus-dir`).
2. Convert Papirus SVGs into `generated/papercraft/`.

   ```bash
   ./convert_papirus.py --all --contexts apps places mimetypes devices emblems
   ```

3. Generate uniform borderless `24×24` Arcade templates from the finalized Papercraft stack.

   ```bash
   ./build_arcade.py --all --grid 24
   ```

4. Lint and build both variants with `--include-generated`.

   ```bash
   ./diecut.py lint --variant both --include-generated
   ./diecut.py build --variant both --include-generated --cache
   ```

---

## Integrate a shell or wallpaper hook

**End result:** automatic icon recoloring whenever your shell or wallpaper tool updates `~/.config/diecut/diecut.toml`.

**Assumes:** [Build cache](../README.md#build-cache), [`adapters/README.md`](../adapters/README.md).

1. Configure your shell or palette generator (Noctalia, Matugen, Wallust, Pywal, or a custom script) to write `~/.config/diecut/diecut.toml` following [`diecut.toml`](reference.md#diecuttoml).
2. Point its post-apply hook at [`build`](reference.md#build).

   ```bash
   /path/to/diecut/diecut.py build --variant both --include-generated --cache
   ```

Unchanged palettes and templates hit the [build cache](../README.md#build-cache) and exit immediately.
