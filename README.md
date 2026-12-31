<div align="center">

# diecut

**Dynamic Papercraft & borderless 24×24 Arcade Linux icon themes — driven by one palette file.**

Recolor your entire desktop — apps, folders, and file types — from a single shell-agnostic TOML config.

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg)](LICENSE)
![CI](https://github.com/white-wolf-err/diecut/actions/workflows/ci.yml/badge.svg)
![Variants: Papercraft & Arcade 24x24](https://img.shields.io/badge/variants-Papercraft%20%C2%B7%20Arcade%2024%C3%9724-bb9af7.svg)
![Presets: 6](https://img.shields.io/badge/presets-6%20themes-7aa2f7.svg)
![Python: 3.11+](https://img.shields.io/badge/python-3.11%2B-8faef6.svg)

**[Gallery](#gallery)** · **[Presets](#presets)** · **[Quick start](#quick-start)** · **[How it works](#how-it-works)** · **[Docs](#documentation)**

<br>

![diecut Papercraft and Arcade across Tokyo Night, Catppuccin Mocha, Nord, Gruvbox Dark, Rosé Pine, and Catppuccin Latte](docs/assets/hero-themes.png)

</div>

---

## Why diecut?

Static icon packs hardcode hex colors across thousands of SVGs. Switching colorschemes means hunting for another pack with different silhouettes and missing apps. `diecut` separates **geometry** from **color** once.

| Capability | What it gives you |
| :--- | :--- |
| **One template, any palette** | Every `.svg.tpl` uses 11 semantic `{{ icon_* }}` tokens — recolor every icon from one TOML file. |
| **Two matching variants** | **Papercraft** (`512×512` layered flat SVG with hard shadows) and **Arcade** (borderless `24×24` pixel art). |
| **Faithful silhouettes** | Handcrafted overrides follow each app's real upstream logo with bare marks — no arbitrary boxed tiles. |
| **Zero Python deps** | Pure Python 3.11+ stdlib; uses `rsvg-convert` and `gtk-update-icon-cache` for rendering and caching. |
| **Shell-agnostic hooks** | Works with Noctalia, Matugen, Wallust, Pywal, or any script that writes TOML; unchanged builds exit immediately via hash cache. |
| **Cross-context symlinks** | Preserves links like `application-zip -> ../apps/ark.svg` without falling back to mismatched themes. |

---

## Gallery

### Two matching variants, one palette

![Close-up comparison of diecut Papercraft (512x512 layered SVG) and Arcade (24x24 borderless pixel art) in Tokyo Night](docs/assets/papercraft-vs-arcade.png)

### Papercraft across 6 themes

Every row below is rendered directly from [`presets/*.toml`](presets/) through [`diecut.py`](docs/reference.md#diecutpy) using the same `.svg.tpl` sources.

![diecut Papercraft across Tokyo Night, Catppuccin Mocha, Nord, Gruvbox Dark, Rosé Pine, and Catppuccin Latte](docs/assets/themes-papercraft.png)

### Arcade (24×24 borderless) across 6 themes

![diecut Arcade 24x24 borderless across Tokyo Night, Catppuccin Mocha, Nord, Gruvbox Dark, Rosé Pine, and Catppuccin Latte](docs/assets/themes-arcade.png)

> **Light-mode tip:** In [`mode = "light"`](docs/reference.md#palette-derivation) (such as **Catppuccin Latte**), `diecut.py` offsets `icon_paper` 14% from the light background so outer paper silhouettes (`Noctalia`, `mpv`, `Luciole`) stay crisp on light surfaces. Override `icon_paper` explicitly in your TOML to tune contrast further.

### Folders, custom home directories & file types

![Folders, custom home directories, and file types in Tokyo Night for Papercraft and Arcade](docs/assets/folder-file-showcase.png)

---

## Presets

Switch to any built-in preset with [`--config`](docs/reference.md#global-options). Add `--include-generated` after generating the full Papirus base set.

| Preset | Mode | Primary (`icon_main`) | Accent (`icon_mark`) | Surface (`icon_body`) | File |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Tokyo Night** *(default)* | Dark | `#7aa2f7` | `#bb9af7` | `#1a1b26` | [`tokyo-night.toml`](presets/tokyo-night.toml) |
| **Catppuccin Mocha** | Dark | `#89b4fa` | `#cba6f7` | `#1e1e2e` | [`catppuccin-mocha.toml`](presets/catppuccin-mocha.toml) |
| **Nord** | Dark | `#88c0d0` | `#b48ead` | `#2e3440` | [`nord.toml`](presets/nord.toml) |
| **Gruvbox Dark** | Dark | `#83a598` | `#d3869b` | `#282828` | [`gruvbox-dark.toml`](presets/gruvbox-dark.toml) |
| **Rosé Pine** | Dark | `#c4a7e7` | `#ebbcba` | `#191724` | [`rose-pine.toml`](presets/rose-pine.toml) |
| **Catppuccin Latte** | Light | `#1e66f5` | `#8839ef` | `#e6e9ef` | [`catppuccin-latte.toml`](presets/catppuccin-latte.toml) |

```bash
./diecut.py --config presets/nord.toml build --variant both --cache
```

---

## Quick start

### Option A: Download prebuilt release archives

Grab any preset (`.tar.xz` with `6,235` Papercraft or `6,244` Arcade SVGs, `~5,640` symlinks, `LICENSE`, and `NOTICE.md`) from [GitHub Releases](https://github.com/white-wolf-err/diecut/releases/latest) and extract directly into `~/.local/share/icons/`:

```bash
mkdir -p ~/.local/share/icons
tar -xf diecut-papercraft-tokyo-night.tar.xz -C ~/.local/share/icons/
tar -xf diecut-arcade-tokyo-night.tar.xz -C ~/.local/share/icons/
```

Each preset extracts to its own directory (e.g. `diecut-papercraft-nord`), so multiple presets can coexist.

### Option B: Clone and run `install.sh`

`install.sh` checks Python 3.11+ (plus optional `rsvg-convert`, `gtk-update-icon-cache`, and Papirus), builds your chosen variant(s) and preset, installs into `~/.local/share/icons`, and can activate the theme in existing GTK/Qt/KDE configs.

```bash
git clone https://github.com/white-wolf-err/diecut.git
cd diecut
./install.sh                                       # interactive setup
# or non-interactive:
./install.sh --yes --preset nord --with-generated --activate arcade
```

See [`install.sh` reference](docs/reference.md#installsh) for all flags (including `--copy`, `--config`, `--install-dir`, `--dry-run`, and `--uninstall`).

<details>
<summary>Manual build steps (without install.sh)</summary>

#### 1. Clone, lint, and build

```bash
git clone https://github.com/white-wolf-err/diecut.git
cd diecut
./diecut.py lint --variant both
./diecut.py build --variant both --cache
```

#### 2. Link into `~/.local/share/icons`

```bash
mkdir -p ~/.local/share/icons
ln -sfn "$PWD/dist/diecut-papercraft" ~/.local/share/icons/diecut-papercraft
ln -sfn "$PWD/dist/diecut-arcade" ~/.local/share/icons/diecut-arcade
```

</details>

#### 3. Activate or switch themes

Use the standalone [`switch_theme.py`](docs/reference.md#switch_themepy) helper to set `diecut-papercraft` or `diecut-arcade` (or any preset release archive like `diecut-arcade-nord`) across your whole desktop or just one DE, with automatic snapshots and one-command rollback:

```bash
./switch_theme.py                                      # interactive picker on a TTY
./switch_theme.py status                               # inspect active theme across all DEs
./switch_theme.py diecut-arcade                        # switch everywhere detected
./switch_theme.py set papercraft --de kde              # switch KDE/Qt/GTK only
./switch_theme.py set diecut-arcade-nord --flatpak     # also grant Flatpak read access
./switch_theme.py toggle                               # flip papercraft <-> arcade
./switch_theme.py restore latest                       # undo the last switch
```

See [`switch_theme.py` reference](docs/reference.md#switch_themepy) for all DE profiles (`gnome`, `kde`, `xfce`, `cosmic`, `cinnamon`, `mate`, `lxqt`, `lxde`, `hyprland`, `sway`, `niri`, etc.), `--system` defaults under `/etc`, `--dry-run`, and `--json`.

<details>
<summary>Manual GTK, Qt, and KDE config paths</summary>

```bash
# GNOME / GTK / libadwaita
gsettings set org.gnome.desktop.interface icon-theme 'diecut-arcade'
```

- `~/.config/gtk-3.0/settings.ini` → `gtk-icon-theme-name=diecut-arcade`
- `~/.config/gtk-4.0/settings.ini` → `gtk-icon-theme-name=diecut-arcade`
- `~/.config/qt5ct/qt5ct.conf` / `~/.config/qt6ct/qt6ct.conf` → `icon_theme=diecut-arcade`
- `~/.config/kdeglobals` (`[Icons]`) → `Theme=diecut-arcade`

*(Swap `diecut-arcade` for `diecut-papercraft` to switch variants.)*

</details>

#### 4. Optional: expand to 6,230+ icons

This repository commits **108** handcrafted Papercraft and **102** handcrafted Arcade overrides. With a local Papirus `64x64` (plus `32x32/emblems`) install, you can generate the full base set (**6,235** Papercraft / **6,244** Arcade SVGs plus **~5,640** symlinks across `apps`, `places`, `mimetypes`, `devices`, and `emblems`) — follow [Generate the full Papirus and Arcade base sets](docs/guides.md#generate-the-full-papirus-and-arcade-base-sets).

---

## How it works

`diecut` is built from six concepts, ordered so each one builds only on the ones before it.

### Template

A **template** is an SVG file ending in `.svg.tpl` that replaces theme colors with 11 named `{{ icon_* }}` placeholders called **tokens**. One template represents one icon across every colorscheme. See [Color tokens](docs/reference.md#color-tokens) for the full list.

### Palette

A **palette** is the concrete hex mapping assigned to those 11 tokens. You supply either the 11 tokens directly or base semantic colors (`background`, `foreground`, `accent`, and optional accents) in [`diecut.toml`](docs/reference.md#diecuttoml), and [`diecut.py`](docs/reference.md#diecutpy) derives the rest. A **preset** is a ready-made palette file under [`presets/`](presets/).

### Variant

A **variant** is a visual style compiled from templates into its own Freedesktop icon theme under `dist/`:

- **`papercraft`** → `dist/diecut-papercraft/` (`512×512` layered geometry with flat hard drop shadows).
- **`arcade`** → `dist/diecut-arcade/` (`24×24` borderless pixel art on a `20`-unit grid, with optional 1px `--outline`; fine-detail monograms, folders, and file glyphs may remain on `32×32`).

Both variants share the same token names and palette file. See [DESIGN.md](DESIGN.md) for exact geometry and style rules.

### Source layer

A **source layer** sets override priority when the same icon name exists in more than one place. Higher layers replace lower layers cleanly:

1. `generated/<variant>/` — optional auto-templated base icons (lowest priority; enabled with [`--include-generated`](docs/reference.md#build)).
2. `reference/omarchy/` — optional read-only MIT-licensed upstream clone ([omacom/omarchy](https://github.com/omacom/omarchy); never committed).
3. `icons/<variant>/` — handcrafted overrides in this repository (highest priority).

### Alias

An **alias** is a symlink from an alternate icon name (such as `gnome-boxes` or `application-zip`) to a rendered template. Aliases live in [`manifests/aliases.toml`](docs/reference.md#aliases) and [`manifests/papirus-links.json`](docs/reference.md#papirus-links), and [`diecut.py`](docs/reference.md#build) resolves both chained and cross-context (`../apps/ark.svg`) targets without leaving broken links.

### Build cache

The **build cache** records a hash of the resolved palette, template sources, and manifest files in `dist/<theme>/.diecut-hash`. Re-running [`diecut.py build`](docs/reference.md#build) with unchanged inputs exits immediately as a no-op, keeping shell and wallpaper hooks fast.

<details>
<summary>Included handcrafted overrides (108 Papercraft · 127 Arcade)</summary>

- **Papercraft apps (99):**
  - *Adobe Creative Cloud (20):* `acroread`, `AdobeAfterEffect`, `AdobeAnimate`, `AdobeAudition`, `AdobeBridge`, `AdobeCharacterAnimator`, `AdobeDimension`, `AdobeDreamweaver`, `AdobeFresco`, `AdobeIllustrator`, `AdobeIncopy`, `AdobeIndesign`, `AdobeLightroom`, `AdobeLightroomClassic`, `AdobeMediaEncoder`, `AdobePhotoshop`, `AdobePremierePro`, `AdobePremiereRush`, `AdobeUpdate`, `AdobeXD`
  - *ArtCraft Suite (20):* `ai.storyteller.anicraft`, `ai.storyteller.artcraft-launcher`, `ai.storyteller.boxcraft`, `ai.storyteller.cadcraft`, `ai.storyteller.deckcraft`, `ai.storyteller.designcraft`, `ai.storyteller.effectcraft`, `ai.storyteller.figcraft`, `ai.storyteller.filmcraft`, `ai.storyteller.fontcraft`, `ai.storyteller.gridcraft`, `ai.storyteller.lightcraft`, `ai.storyteller.loopcraft`, `ai.storyteller.materialcraft`, `ai.storyteller.pdfcraft`, `ai.storyteller.photocraft`, `ai.storyteller.soundcraft`, `ai.storyteller.texturecraft`, `ai.storyteller.vectorcraft`, `ai.storyteller.wordcraft`
  - *Popular Flathub & cross-distro apps (21):* `actualbudget`, `affinity-designer`, `affinity-photo`, `affinity-publisher`, `ai.jan.Jan`, `com.modrinth.ModrinthApp`, `com.orcaslicer.OrcaSlicer`, `com.protonvpn.www`, `com.usebruno.Bruno`, `dev.lizardbyte.app.Sunshine`, `io.anytype.anytype`, `io.appflowy.AppFlowy`, `io.github.ilya_zlobintsev.LACT`, `io.github.kolunmi.Bazaar`, `io.podman_desktop.PodmanDesktop`, `me.proton.Pass`, `neovide`, `net.nokyan.Resources`, `one.ablaze.floorp`, `org.kde.plasmatube`, `org.spotube.spotube`
  - *Other apps (38):* `Alacritty`, `applications-system`, `brave-origin`, `btop`, `cachy-update-blue`, `cachyos-pi`, `com.interversehq.qView`, `com.mitchellh.ghostty`, `com.system76.CosmicFiles`, `com.system76.CosmicScreenshot`, `com.system76.CosmicSettings`, `com.system76.CosmicTerm`, `com.system76.CosmicViewer`, `dev.edfloreshz.CosmicTweaks`, `dev.lemmy.swash`, `dev.noctalia.luciole`, `helium-browser`, `iloader`, `kitty`, `LimineSnapperSync`, `localsend`, `mpv`, `noctalia`, `nwg-look`, `omayt`, `opera-gx`, `org.cachyos.hello`, `org.cachyos.KernelManager`, `org.cachyos.scx-manager`, `org.gnome.Boxes`, `org.mandara.studio`, `qt5ct`, `qt6ct`, `rocks.koreader.KOReader`, `shelly`, `vkcube`, `vkcubepp`, `yazi`
- **Papercraft places (7) & mimetypes (2):** `folder-academics`, `folder-backend`, `folder-brave`, `folder-config`, `folder-forge`, `folder-go`, `user-desktop`, `text-x-c++src`, `text-x-rust`
- **Arcade apps (79):** the same 20 *Adobe Creative Cloud* + 20 *ArtCraft Suite* + 21 *Popular Flathub & cross-distro* overrides above, plus `ark`, `btop`, `document-viewer`, `helium-browser`, `iloader`, `LimineSnapperSync`, `omayt`, `opera-gx`, `org.mandara.studio`, `pulseeffects`, `qt5ct`, `qt6ct`, `qvidcap`, `rocks.koreader.KOReader`, `vim`, `virt-manager`, `vscode`, `yazi`
- **Arcade places (16) & mimetypes (32):** `folder`, `folder-academics`, `folder-backend`, `folder-brave`, `folder-config`, `folder-documents`, `folder-download`, `folder-downloads`, `folder-forge`, `folder-git`, `folder-go`, `folder-pictures`, `folder-projects`, `folder-publicshare`, `folder-videos`, `user-desktop`, `application-json`, `application-pdf`, `application-vnd.oasis.opendocument.database`, `application-vnd.oasis.opendocument.formula`, `application-vnd.oasis.opendocument.graphics`, `application-x-bittorrent`, `application-x-font-ttf`, `application-x-iso`, `application-x-javascript`, `application-x-mswinurl`, `application-x-sqlite2`, `application-x-zerosize`, `application-xml`, `application-yaml`, `text-css`, `text-x-c++src`, `text-x-changelog`, `text-x-csrc`, `text-x-generic`, `text-x-generic-template`, `text-x-go`, `text-x-install`, `text-x-java`, `text-x-log`, `text-x-markdown`, `text-x-ms-regedit`, `text-x-ruby`, `text-x-rust`, `text-x-script`, `x-office-document`, `x-office-presentation`, `x-office-spreadsheet`

</details>

<details>
<summary>Why generated icons and upstream clones are git-ignored</summary>

`generated/` holds 12,000+ auto-converted templates (~54 MB) derived from locally installed Papirus icons and upstream reference clones. Keeping `generated/`, `reference/`, and `dist/` out of Git keeps repository history tiny, diffs readable, and third-party licensing clean. Run [Generate the full Papirus and Arcade base sets](docs/guides.md#generate-the-full-papirus-and-arcade-base-sets) once on any machine where you want all 6,100+ icons.

</details>

---

## Documentation

| Document | Purpose |
| :--- | :--- |
| [docs/guides.md](docs/guides.md) | Step-by-step tasks: switch presets, write a custom palette, add an icon, assign folder icons, generate the Papirus base, wire a shell hook |
| [docs/reference.md](docs/reference.md) | Exact CLI reference, `diecut.toml` schema, all 11 tokens, derivation rules, and manifest formats |
| [DESIGN.md](DESIGN.md) | Art-direction and SVG geometry specification for Papercraft and Arcade |
| [adapters/README.md](adapters/README.md) | Shell-agnostic adapter contract for wallpaper and theme hooks |
| [AGENTS.md](AGENTS.md) | Concise workflow and verification rules for coding agents working in this repo |

---

## License & credits

Licensed under **GPL-3.0-or-later** — see [LICENSE](LICENSE). Third-party attributions (`omacom/omarchy` under MIT, `PapirusDevelopmentTeam/papirus-icon-theme` under GPL-3.0, and application trademark notices) live in [NOTICE.md](NOTICE.md).
