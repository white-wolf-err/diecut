# diecut

Dynamic Papercraft + Arcade (32×32) Linux icon themes powered by Omarchy's
11-token `.svg.tpl` contract and a single shell-agnostic `diecut.toml` config.

## Layout

- `reference/` — read-only upstream clones (`omacom/omarchy` & `sabb4th/omarchy-icons`)
- `icons/papercraft/` — handcrafted Papercraft overrides and custom `.svg.tpl` icons (highest priority)
- `icons/arcade/` — handcrafted 32×32 Arcade overrides (highest priority)
- `generated/papercraft/` — auto-templated Papirus base icons (lowest priority)
- `generated/arcade/` — uniform 32×32 pixel-art templates generated from the finalized Papercraft set
- `manifests/` — symlink aliases (`aliases.toml`, `papirus-links.json`)
- `adapters/` — optional shell adapter contract/examples (core stays shell-agnostic)
- `dist/` — compiled Freedesktop icon themes (`diecut-papercraft/`, `diecut-arcade/`, git-ignored)
- `DESIGN.md` — full art direction & technical spec

## Usage

```bash
./diecut.py palette                                     # Show resolved 11-token palette
./diecut.py lint --variant both --include-generated     # Validate all Papercraft + Arcade templates
./diecut.py build --variant papercraft --include-generated --cache
./diecut.py build --variant arcade --include-generated --cache
./diecut.py build --variant both --include-generated --cache
./convert_papirus.py --all --contexts apps places mimetypes devices
./build_arcade.py --all --grid 32                       # Regenerate uniform 32x32 Arcade set
./tag_git_folders.py --dry-run                          # Preview folders matching 'git' word token
```
