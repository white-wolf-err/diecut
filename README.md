# diecut

Dynamic **Papercraft** and **Arcade (32×32 borderless)** Linux icon themes rendered from one shell-agnostic palette file. Swap your desktop colors once, rebuild both themes in place, and keep every app, folder, and file icon cohesive.

![diecut Papercraft and Arcade across Tokyo Night, Catppuccin Mocha, Nord, Gruvbox Dark, Rosé Pine, and Catppuccin Latte](docs/assets/hero-themes.png)

- One `.svg.tpl` template set drives every palette — no forked icon packs per colorscheme.
- Two matching variants: layered **Papercraft** (`512×512`) and crisp **Arcade** (`32×32` borderless pixel art).
- Shell-agnostic by design: works with any desktop, launcher, or wallpaper generator that can write TOML.
- Zero external Python dependencies (Python 3.11+ stdlib); `rsvg-convert` and `gtk-update-icon-cache` are used for conversion and caching.

---

## Quick start

Clone the repository and build the included handcrafted icons with the default Tokyo Night palette.

```bash
git clone https://github.com/white-wolf-err/diecut.git
cd diecut
./diecut.py lint --variant both
./diecut.py build --variant both --cache
```

Symlink the compiled themes into your user icon directory.

```bash
mkdir -p ~/.local/share/icons
ln -sfn "$PWD/dist/diecut-papercraft" ~/.local/share/icons/diecut-papercraft
ln -sfn "$PWD/dist/diecut-arcade" ~/.local/share/icons/diecut-arcade
```

Switch to any shipped preset with [`--config`](docs/reference.md#global-options).

```bash
./diecut.py --config presets/catppuccin-mocha.toml build --variant both --cache
```

Apply `diecut-papercraft` or `diecut-arcade` in your GTK, Qt, KDE, or shell icon-theme setting. To expand coverage from ~60 handcrafted icons to **6,100+ icons** from a local Papirus install, follow [Generate the full Papirus and Arcade base sets](docs/guides.md#generate-the-full-papirus-and-arcade-base-sets).

---

## Theme gallery

Every image below is rendered directly from [`presets/*.toml`](presets/) through [`diecut.py`](docs/reference.md#diecutpy) using the same `.svg.tpl` sources.

### Papercraft across 6 themes

![diecut Papercraft across Tokyo Night, Catppuccin Mocha, Nord, Gruvbox Dark, Rosé Pine, and Catppuccin Latte](docs/assets/themes-papercraft.png)

### Arcade (32×32 borderless) across 6 themes

![diecut Arcade 32x32 borderless across Tokyo Night, Catppuccin Mocha, Nord, Gruvbox Dark, Rosé Pine, and Catppuccin Latte](docs/assets/themes-arcade.png)

> Light-theme note: in [`mode = "light"`](docs/reference.md#palette-derivation) (such as **Catppuccin Latte**), `icon_paper` maps to the light background color, so outer shapes filled with `icon_paper` (`Noctalia`, `mpv`, `Luciole`) sit quietly against pure `#eff1f5`. Set an explicit `icon_paper` override in your TOML if you want stronger outer contrast on light surfaces.

### Folders, custom home directories & file types

![Folders, custom home directories, and file types in Tokyo Night for Papercraft and Arcade](docs/assets/folder-file-showcase.png)

---

## How it works

Static icon packs hardcode hex colors inside thousands of SVGs. Changing from Tokyo Night to Nord forces you to install a different theme with inconsistent app coverage. `diecut` solves this with six concepts, introduced in the order they build on one another.

### Template

A **template** is an SVG file ending in `.svg.tpl` that replaces theme colors with 11 named `{{ icon_* }}` placeholders called **tokens**. One template represents one icon across every colorscheme. See [Color token contract](docs/reference.md#color-tokens) for the full list of token names and roles.

### Palette

A **palette** is the concrete hex mapping assigned to those 11 tokens. You supply either the 11 tokens directly or base semantic colors (`background`, `foreground`, `accent`, and optional accents) in [`diecut.toml`](docs/reference.md#diecuttoml), and [`diecut.py`](docs/reference.md#diecutpy) derives the rest. A **preset** is a ready-made palette file under [`presets/`](presets/).

### Variant

A **variant** is a visual style compiled from templates into its own Freedesktop icon theme under `dist/`:

- **`papercraft`** → `dist/diecut-papercraft/` (`512×512` layered geometry with flat hard drop shadows).
- **`arcade`** → `dist/diecut-arcade/` (`32×32` borderless pixel art on a `15`-unit grid, with optional 1px `--outline`).

Both variants share the same token names and palette file. See [DESIGN.md](DESIGN.md) for the exact geometry and style rules.

### Source layer

A **source layer** sets override priority when the same icon name exists in more than one place. Higher layers replace lower layers cleanly:

1. `generated/<variant>/` — optional auto-templated base icons (lowest priority; enabled with [`--include-generated`](docs/reference.md#build)).
2. `reference/` — optional read-only upstream clones (`omacom/omarchy` and `sabb4th/omarchy-icons`; never committed).
3. `icons/<variant>/` — handcrafted overrides in this repository (highest priority).

### Alias

An **alias** is a symlink from an alternate icon name (such as `gnome-boxes` or `application-zip`) to a rendered template. Aliases live in [`manifests/aliases.toml`](docs/reference.md#aliases) and [`manifests/papirus-links.json`](docs/reference.md#papirus-links), and [`diecut.py`](docs/reference.md#build) resolves both chained and cross-context (`../apps/ark.svg`) targets without leaving broken links.

### Build cache

The **build cache** records a hash of the resolved palette, template sources, and manifest files in `dist/<theme>/.diecut-hash`. Re-running [`diecut.py build`](docs/reference.md#build) with unchanged inputs exits immediately as a no-op, making shell or wallpaper hooks fast.

<details>
<summary>Why the full generated set is git-ignored</summary>

`generated/` contains 12,000+ auto-converted templates (~54 MB) derived from locally installed Papirus icons and upstream reference clones. Keeping `generated/`, `reference/`, and `dist/` out of Git keeps history small, diffs readable, and licensing clean. Run [Generate the full Papirus and Arcade base sets](docs/guides.md#generate-the-full-papirus-and-arcade-base-sets) once on any machine where you want all 6,100+ icons.

</details>

---

## Documentation

| Document | Purpose |
| :--- | :--- |
| [docs/guides.md](docs/guides.md) | Step-by-step tasks: switch presets, write a custom palette, add an icon, assign folder icons, generate the full Papirus base, wire a shell hook |
| [docs/reference.md](docs/reference.md) | Exact CLI reference, `diecut.toml` schema, all 11 tokens, derivation rules, and manifest formats |
| [DESIGN.md](DESIGN.md) | Art-direction and SVG geometry specification for Papercraft and Arcade |
| [adapters/README.md](adapters/README.md) | Shell-agnostic adapter contract for wallpaper/theme hooks |
| [AGENTS.md](AGENTS.md) | Concise workflow and verification rules for coding agents working in this repo |

---

## License & credits

Licensed under **GPL-3.0-or-later** — see [LICENSE](LICENSE). Third-party attributions (including `omacom/omarchy` under the MIT License, `PapirusDevelopmentTeam/papirus-icon-theme` under GPL-3.0, and application trademark notices) live in [NOTICE.md](NOTICE.md).
