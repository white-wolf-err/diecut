# Reference

One entry per CLI command, configuration section, color token, and manifest file. For concepts and reading order, start at [How it works](../README.md#how-it-works).

---

## `install.sh`

Interactive (when stdin is a TTY) and scriptable installer for cloned checkouts. Checks Python 3.11+, optional `rsvg-convert`, `gtk-update-icon-cache`, and Papirus (auto-detecting `~/.local/share/icons/Papirus`, `$XDG_DATA_HOME/icons/Papirus`, `/usr/share/icons/Papirus`, and `/usr/local/share/icons/Papirus`), prints distro-specific install hints without running `sudo`, optionally generates `generated/`, builds into `dist/`, installs via symlink or copy, and can update existing GTK/Qt/KDE configs.

```bash
./install.sh [OPTIONS]
```

| Flag | Default | Effect |
| :--- | :--- | :--- |
| `-y`, `--yes`, `--non-interactive` | off | Skips prompts and uses flags/defaults. |
| `--variant {papercraft,arcade,both}` | `both` | Variant(s) to build and install. |
| `--preset SLUG` | `tokyo-night` | Preset name under `presets/`. |
| `--config PATH` | — | Custom `diecut.toml` (overrides `--preset`). |
| `--install-dir PATH` | `~/.local/share/icons` | Target icons directory. |
| `--mode {symlink,copy}` / `--copy` | `symlink` | Links `dist/` or copies standalone theme dirs. |
| `--with-generated` / `--no-generated` | auto | Includes `generated/` (builds from Papirus if missing) or builds handcrafted overrides only. |
| `--rebuild-generated` | off | Forces regenerating `generated/` from Papirus. |
| `--papirus-dir PATH` | auto-detected | Explicit Papirus theme directory. |
| `--save-config` | off | Copies selected config to `$XDG_CONFIG_HOME/diecut/diecut.toml` (backs up existing to `.bak`). |
| `--activate {none,papercraft,arcade}` | `none` (prompted interactively) | Updates existing desktop configs via [`switch_theme.py`](#switch_themepy) (skips COSMIC unless `--cosmic` is passed). |
| `--cosmic` | off | Also updates active `libcosmic` `v2/icon_theme` files when activating. |
| `--no-cache` | off | Skips `gtk-update-icon-cache` / `gtk4-update-icon-cache`. |
| `--uninstall` | off | Removes `diecut-papercraft` / `diecut-arcade` from `--install-dir`. |
| `--dry-run` | off | Prints planned commands without modifying files. |

---

## `switch_theme.py`

Standalone Python 3.8+ standard-library switcher (zero imports from the rest of the repo) that applies `diecut-*` or any Freedesktop icon theme across Linux DEs/toolkits or system-wide `/etc` defaults, with atomic config writes, symlink safety, inherited-theme checks, rollback snapshots, cache refresh, and live daemon reloads.

```bash
./switch_theme.py [status | list | backups | restore | toggle | set <theme>] [OPTIONS]
```

Running `./switch_theme.py` with no arguments opens an interactive picker on a TTY (or prints `status` when non-interactive). Passing a theme name directly (e.g. `./switch_theme.py diecut-arcade`) is shorthand for `set <theme>`. Shorthands `papercraft` and `arcade` expand to `diecut-papercraft` and `diecut-arcade`.

### Subcommands

| Command | Effect |
| :--- | :--- |
| `set <theme>` | Applies `<theme>` (or `--variant` / `--preset`) across selected targets and saves a rollback snapshot under `$XDG_STATE_HOME/diecut/backups/`. |
| `toggle` | Flips active `diecut-papercraft` ↔ `diecut-arcade` while preserving any preset suffix (e.g. `-nord`). |
| `status` | Reports active icon theme across detected targets, flags mismatches and missing themes, and shows Flatpak access. |
| `list [--all] [--system]` | Lists installed `diecut-*` themes (`--all` includes system themes). |
| `backups [--system]` | Lists saved rollback snapshots. |
| `restore [ID\|latest]` | Restores files, `gsettings`, and `xfconf` values from a saved snapshot. |

### Key options

| Flag | Effect |
| :--- | :--- |
| `--target`, `--only LIST` | Comma-separated or repeatable target(s): `gnome`, `gtk2`, `gtk3`, `gtk4`, `kde`, `qt5`, `qt6`, `cosmic`, `xfce`, `cinnamon`, `mate`, `lxqt`, `lxde`, `xsettingsd`, `flatpak`, `all`. |
| `--exclude LIST` | Skip specified target(s). |
| `--de PROFILE` | Scope by desktop profile: `auto`, `all`, `gnome`, `ubuntu`, `pop`, `budgie`, `kde`/`plasma`, `xfce`, `cinnamon`, `mate`, `cosmic`, `lxqt`, `lxde`, `wlroots`, `hyprland`, `sway`, `niri`, `river`, `i3`, `bspwm`, `awesome`, `openbox`, `labwc`. |
| `--variant {papercraft,arcade}` / `--preset SLUG` | Resolve `diecut-<variant>[-<preset>]` without typing the full name. |
| `--create` | Create missing config files for explicitly targeted toolkits/DEs. |
| `--cosmic-bundles` | Also update saved `CosmicThemeBundle.*` presets (by default only active `CosmicTheme.{Dark,Light}{,.Builder}` files are touched). |
| `--flatpak` | Run `flatpak override --user --filesystem=xdg-data/icons:ro` (or `~/.icons:ro`) for sandboxed apps. |
| `--system` | Update `/etc/gtk-3.0/settings.ini`, `/etc/gtk-4.0/settings.ini`, `/etc/xdg/kdeglobals`, and `/etc/dconf/db/local.d/00-diecut-icons` (requires root and a theme installed under `/usr/share/icons` or `/usr/local/share/icons`). |
| `--force` | Proceed even if the theme is missing from expected icon directories. |
| `--no-backup` / `--no-refresh` | Skip snapshot creation or icon-cache/daemon reloads (`gtk-update-icon-cache`, `gtk4-update-icon-cache`, `dconf update`, `xsettingsd` `SIGHUP`, KDE `KIconLoader` signal). |
| `--dry-run` / `--json` | Preview changes without writing, or emit structured JSON output. |

---

## `diecut.py`

Main CLI for inspecting [palettes](../README.md#palette), validating [templates](../README.md#template), and compiling Freedesktop icon themes.

### Global options

| Option | Default | Effect |
| :--- | :--- | :--- |
| `--config PATH` | `$XDG_CONFIG_HOME/diecut/diecut.toml`, then `./diecut.toml`, then built-in Tokyo Night | Loads a specific TOML palette and theme config. |

### `palette`

Prints the resolved 11-token [palette](../README.md#palette) after applying derivation rules and direct `icon_*` overrides. Concept: [Palette](../README.md#palette).

```bash
./diecut.py [--config PATH] palette
```

### `lint`

Validates `.svg.tpl` files for well-formed XML, unknown placeholders, and hardcoded hex color literals. Concept: [Template](../README.md#template).

```bash
./diecut.py lint [--variant {papercraft,arcade,both}] [--include-generated]
```

| Flag | Default | Effect |
| :--- | :--- | :--- |
| `--variant` | `papercraft` | Selects `papercraft`, `arcade`, or `both`. |
| `--include-generated` | off | Includes templates under `generated/<variant>/`. |

### `build`

Renders templates and [alias](../README.md#alias) symlinks into `dist/diecut-<variant>/`, writes `index.theme`, and updates the [build cache](../README.md#build-cache). Concept: [Variant](../README.md#variant).

```bash
./diecut.py [--config PATH] build \
  [--variant {papercraft,arcade,both}] \
  [--output PATH] \
  [--force] \
  [--include-generated] \
  [--cache]
```

| Flag | Default | Effect |
| :--- | :--- | :--- |
| `--variant` | `papercraft` | Builds `papercraft`, `arcade`, or `both`. |
| `--output PATH` | `dist/diecut-<variant>` | Overrides the output directory (single-variant builds). |
| `--force` | off | Ignores the [build cache](../README.md#build-cache) hash and rebuilds. |
| `--include-generated` | off | Adds `generated/<variant>/` as the lowest [source layer](../README.md#source-layer). |
| `--cache` | off | Runs `gtk-update-icon-cache` on each built theme. |

---

## `convert_papirus.py`

Converts a local Papirus icon set (`64x64`, plus `32x32/emblems` for `emblems` — auto-detected across user and system icon dirs, or via `--papirus-dir`) into `generated/papercraft/` templates and regenerates [`manifests/papirus-links.json`](#papirus-links). Concept: [Source layer](../README.md#source-layer).

```bash
./convert_papirus.py (--pilot | --all) \
  [--contexts {apps,places,mimetypes,devices,emblems} ...] \
  [--papirus-dir PATH]
```

| Flag | Default | Effect |
| :--- | :--- | :--- |
| `--pilot` | required (or `--all`) | Renders a side-by-side conversion check sheet. |
| `--all` | required (or `--pilot`) | Converts all matching Papirus icons into `generated/papercraft/`. |
| `--contexts` | `apps` | Limits conversion to selected contexts (`apps`, `places`, `mimetypes`, `devices`, `emblems`). |
| `--papirus-dir PATH` | auto-detected | Path to Papirus theme dir (checks `$XDG_DATA_HOME/icons/Papirus`, `~/.local/share/icons/Papirus`, `/usr/share/icons/Papirus`, `/usr/local/share/icons/Papirus`). |

---

## `build_arcade.py`

Converts finalized Papercraft templates into uniform pixel-art templates under `generated/arcade/` using sentinel-color majority-vote downsampling. Concept: [Variant](../README.md#variant) and [DESIGN.md](../DESIGN.md#3-arcade-style-spec).

```bash
./build_arcade.py (--benchmark | --all) \
  [--grid {16,20,24,28,32}] \
  [--outline] \
  [--alpha-thresh FLOAT] \
  [--supersample INT] \
  [--jobs INT] \
  [--contexts {apps,places,mimetypes,devices,emblems} ...]
```

| Flag | Default | Effect |
| :--- | :--- | :--- |
| `--benchmark` | required (or `--all`) | Renders a grid-size comparison sheet on sample icons. |
| `--all` | required (or `--benchmark`) | Converts the Papercraft source stack into `generated/arcade/`. |
| `--grid` | `24` | Pixel grid resolution (`16`, `20`, `24`, `28`, or `32`). Default `24` balances crisp retro pixelation with legibility; `pad=2` on `mimetypes` aligns auto-converted sheets with handcrafted heights. |
| `--outline` | off | Adds a 1px `icon_shadow` outer border (default is borderless). |
| `--no-outline` | — | Deprecated alias; borderless is now the default. |
| `--alpha-thresh` | see source | Alpha coverage cutoff for cell occupancy. |
| `--supersample` | see source | Supersampling multiplier before majority-vote pooling. |
| `--jobs` | CPU count | Parallel worker processes. |
| `--contexts` | all | Limits generation to selected contexts (`apps`, `places`, `mimetypes`, `devices`, `emblems`). Auto-converted `mimetypes` use `pad=1` to match hand-pixeled 26-cell height. |

---

## `package_release.py`

Packages redistributable `.tar.xz` archives (with `LICENSE`, `NOTICE.md`, `index.theme`, `icon-theme.cache`, normalized `0755`/`0644` permissions, and `SHA256SUMS.txt`) for every preset under `presets/`, refusing any unlicensed `sabb4th-omarchy-icons` source or broken symlink.

```bash
./package_release.py [--out-dir PATH] [--include-generated] \
  [--presets SLUG ...] [--variant {papercraft,arcade,both}]
```

| Flag | Default | Effect |
| :--- | :--- | :--- |
| `--out-dir PATH` | `dist/releases` | Output directory for `.tar.xz` archives and `SHA256SUMS.txt`. |
| `--include-generated` | off | Includes templates under `generated/<variant>/`. |
| `--presets SLUG ...` | all in `presets/` | Limits packaging to selected preset slugs (e.g. `tokyo-night nord`). |
| `--variant` | `both` | Packages `papercraft`, `arcade`, or `both`. |

---

## `tag_git_folders.py`

Tags directories containing `git` as a separated word token (`(?:^|[\s_\-.])git(?:$|[\s_\-.])`, case-insensitive) with `Icon=folder-git` in both `.directory` and GVfs `metadata::custom-icon-name`. Concept: [Alias](../README.md#alias) (Freedesktop themes cannot wildcard-match folder names).

```bash
./tag_git_folders.py [root] [--max-depth N] [--dry-run]
```

| Argument / Flag | Default | Effect |
| :--- | :--- | :--- |
| `root` | `~` | Root directory to scan. |
| `--max-depth N` | see source | Maximum directory depth to traverse. |
| `--dry-run` | off | Prints matching folders without modifying `.directory` or GVfs metadata. |

---

## `diecut.toml`

Configuration file read by [`diecut.py`](#diecutpy) in lookup order: `--config PATH`, `$XDG_CONFIG_HOME/diecut/diecut.toml`, `./diecut.toml`, then built-in Tokyo Night defaults. Concept: [Palette](../README.md#palette).

### `[theme]`

| Key | Default | Role |
| :--- | :--- | :--- |
| `name` | `"diecut-papercraft"` | Internal directory/theme name (`arcade` derives `diecut-arcade`). |
| `display_name` | `"diecut Papercraft"` | `Name=` field written to `index.theme`. |
| `comment` | `"Dynamic Papercraft-style icon theme rendered from diecut.toml"` | `Comment=` field written to `index.theme`. |
| `inherits` | `["Papirus-Dark", "Adwaita", "hicolor"]` | Fallback icon themes listed in `Inherits=`. |

### `[palette]`

Accepts either explicit `icon_*` keys (highest priority), base semantic keys (`background`, `foreground`, `accent`, plus optional `mode`, `bright_foreground`, `dark_foreground`, `darker_background`, `lighter_background`, `dark_background`, `muted`, `blue`, `magenta`, `bright_magenta`, `yellow`, `bright_yellow`, `green`, `red`, `orange`), or both. Ready-made examples live in [`presets/`](../presets/).

#### Palette derivation

When `background`, `foreground`, and `accent` are present, [`load_config`](../diecut.py) derives missing `icon_*` tokens as follows (any explicit `icon_*` key overrides the derived value):

- **`mode = "dark"` (default):** `icon_paper` uses `bright_foreground` (or `foreground`); `icon_body` uses `background`; `icon_shadow` uses `darker_background` (or `mix(bg, #000000, 0.5)`); `icon_contrast` equals `icon_shadow`.
- **`mode = "light"`:** `icon_paper` mixes `background` toward `foreground` by `0.14` so outer paper silhouettes stay visible on light surfaces; `icon_body` uses `lighter_background` (or `mix(bg, fg, 0.06)`); `icon_shadow` mixes `dark_background` toward `foreground`; `icon_contrast` equals `foreground`.
- **`icon_main_end`:** `mix(icon_main, icon_paper, 0.3)`.
- **`icon_mark`:** first qualifying magenta (hue 245–290°), else warm yellow/green/orange (hue 30–55°) separated from `icon_main` by ≥ 25°, else `icon_main` rotated +40°.
- **`icon_edge`:** `muted` when contrast thresholds pass, else `mix(icon_body, fg, 0.25)`.
- **`icon_ink`:** `dark_foreground` when distinct from `icon_paper`, else `mix(icon_paper, icon_body, 0.55)`.

---

## Color tokens

Every [template](../README.md#template) uses only these 11 placeholders. Tokyo Night defaults shown below match [`presets/tokyo-night.toml`](../presets/tokyo-night.toml) and [`diecut.toml`](../diecut.toml). Concept: [Template](../README.md#template).

| Token | Default | Role |
| :--- | :--- | :--- |
| `{{ icon_main }}` | `#7aa2f7` | Primary silhouette and gradient start |
| `{{ icon_main_end }}` | `#8faef6` | Gradient end and lighter primary surface |
| `{{ icon_mark }}` | `#bb9af7` | Secondary focal accent (crescents, badges, cursors) |
| `{{ icon_paper }}` | `#c0caf5` | Bright cutout, document face, or label layer |
| `{{ icon_body }}` | `#1a1b26` | App window, card, or dark container fill |
| `{{ icon_edge }}` | `#414868` | Hairline container border and subtle folder emblems (both variants) |
| `{{ icon_ink }}` | `#565f89` | Muted lines and inactive UI bars |
| `{{ icon_shadow }}` | `#0e0e14` | Flat hard drop shadow (Papercraft) or optional outline (Arcade) |
| `{{ icon_contrast }}` | `#0e0e14` | Highest-contrast detail on `icon_paper` (e.g. eyes, glyphs) |
| `{{ icon_red }}` | `#f7768e` | Rare semantic alert accent |
| `{{ icon_orange }}` | `#eb927b` | Rare semantic warm accent |

---

## Manifests

### `aliases`

[`manifests/aliases.toml`](../manifests/aliases.toml) holds hand-curated [alias](../README.md#alias) symlinks grouped by context (`[apps]`, `[places]`, `[mimetypes]`, `[devices]`). Omit `.svg.tpl` on both sides; cross-context targets use `"<context>/<name>"`.

### `papirus-links`

[`manifests/papirus-links.json`](../manifests/papirus-links.json) stores symlink mappings extracted from Papirus `64x64` by [`convert_papirus.py`](#convert_papiruspy), including cross-context links such as `application-zip -> ../apps/ark`.
