# Noctalia v5 Adapter

Optional template that writes `~/.config/diecut/diecut.toml` whenever Noctalia updates its palette and rebuilds both `diecut` variants via `post_hook`.

## Setup

Copy this directory into Noctalia's user templates folder (or register it under `[theme.templates.user.diecut]` in `~/.config/noctalia/config.toml`):

```toml
[theme.templates.user.diecut]
input_path = "/path/to/diecut/adapters/noctalia/diecut.toml.tmpl"
output_path = "~/.config/diecut/diecut.toml"
post_hook = "bash '/path/to/diecut/adapters/noctalia/apply.sh'"
```

Set `DIECUT_DIR` if your clone is not at `~/Projects/diecut`. Because [`diecut.py build`](../../docs/reference.md#build) checks the [build cache](../../README.md#build-cache), unchanged palettes exit immediately.

For light-mode Noctalia palettes, change `mode = "dark"` to `mode = "light"` in `diecut.toml.tmpl`.
