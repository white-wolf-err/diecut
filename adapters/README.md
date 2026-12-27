# Shell Adapters

`diecut` is shell-agnostic. It does not depend on Noctalia, Omarchy, Matugen, Wallust, or Pywal.

The contract between a shell and `diecut` is a TOML file following the [`diecut.toml` schema](../docs/reference.md#diecuttoml) at `$XDG_CONFIG_HOME/diecut/diecut.toml`, `./diecut.toml`, or `--config <path>`.

After writing the file, invoke [`diecut.py build`](../docs/reference.md#build):

```bash
/path/to/diecut/diecut.py build --variant both --include-generated --cache
```

Unchanged palettes and templates hit the [build cache](../README.md#build-cache) and exit immediately. For step-by-step hook setup, see [Integrate a shell or wallpaper hook](../docs/guides.md#integrate-a-shell-or-wallpaper-hook).

## Available adapters

- [Noctalia v5](noctalia/README.md) — ready-to-use `diecut.toml.tmpl`, `template.toml`, and `apply.sh`.
