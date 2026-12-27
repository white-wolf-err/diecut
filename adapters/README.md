# Shell Adapters

`diecut` is intentionally shell-agnostic. It does **not** depend on Noctalia,
Omarchy, Matugen, Wallust, or Pywal.

The only contract between any shell and `diecut` is a TOML file
(`~/.config/diecut/diecut.toml`, or `./diecut.toml`, or `--config <path>`)
containing either:

- The 11 explicit `icon_*` tokens (`icon_main`, `icon_main_end`, `icon_mark`,
  `icon_paper`, `icon_body`, `icon_edge`, `icon_ink`, `icon_shadow`,
  `icon_contrast`, `icon_red`, `icon_orange`), **or**
- Base semantic colors (`mode`, `background`, `foreground`, `accent`, plus
  optional `bright_foreground`, `dark_foreground`, `darker_background`,
  `muted`, `magenta`, `red`, `orange`) — `diecut.py` derives any missing tokens.

After writing `diecut.toml`, the shell hook simply runs:

```bash
~/Projects/diecut/diecut.py build
```

If the resolved palette and source templates haven't changed, `build` exits
immediately as a no-op.
