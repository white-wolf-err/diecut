# Agent Guide — `diecut`

Read only the reference a branch needs:

- **Creating or editing `.svg.tpl` icons:** read [DESIGN.md](DESIGN.md) for canvas dimensions, shadow/grid rules, and Qt-safe SVG constraints.
- **CLI flags, `diecut.toml` schema, token roles, or manifests:** read [docs/reference.md](docs/reference.md) (check `--help` directly for live flags).
- **Task workflows (new icon, presets, Papirus conversion, folder metadata):** read [docs/guides.md](docs/guides.md).
- **Shell integration or wallpaper hooks:** read [adapters/README.md](adapters/README.md).
- **Licensing, upstream provenance, or public redistribution:** read [NOTICE.md](NOTICE.md).

## Repo invariants

- Put handcrafted overrides under `icons/<variant>/<context>/`; `icons/` overrides `reference/omarchy/` and `generated/` (`sabb4th/omarchy-icons` is never built or shipped).
- Use only the 11 `{{ icon_* }}` tokens in `.svg.tpl` files. Inspect the app's real upstream logo before authoring geometry.
- Default Arcade style is **borderless `24×24`** (`20`-unit pixels, offset `16` inside `512×512`; fine-detail handcrafted overrides like monograms/folders/file emblems may stay on `32×32` `15`-unit pixels). Pass `--outline` to `build_arcade.py` only when an outline is explicitly requested.
- Preserve cross-context symlinks (`../apps/<name>`) when touching `convert_papirus.py`, `diecut.py`, or `manifests/papirus-links.json`.
- Keep `generated/`, `reference/`, `dist/`, and `preview/*.png` out of Git. Put curated README images in `docs/assets/`.

## Completion criteria

Run these checks before finishing any template, script, or doc change:

1. **Templates:** `./diecut.py lint --variant both --include-generated` exits `0` with `0 issue(s)`.
2. **Build & links:** `./diecut.py build --variant both --include-generated --cache` succeeds, and `find dist -xtype l` prints nothing.
3. **Visual QA:** render changed icons via `rsvg-convert` on both dark (`#242636`) and light (`#e8eaf6`) backgrounds (and one alternate preset such as `presets/gruvbox-dark.toml`), then inspect the PNG.
4. **Docs:** verify every relative link and `#anchor` in modified Markdown files resolves, and run `./diecut.py --config <preset> palette` for any new or edited preset.
