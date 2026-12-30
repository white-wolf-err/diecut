# diecut — Art Direction & Technical Spec

Design specification extracted directly from the **191 Papercraft** and **191 Arcade** `.svg.tpl` templates in `reference/` (`183` from `omacom/omarchy` + `8` from `sabb4th/omarchy-icons`) and `omarchy-theme-icon-palette`.

Every new icon (hand-authored, AI-assisted, or scripted) follows this document so the whole theme reads as one cohesive set and stays dynamically recolorable via `diecut.toml` and compatible with Omarchy.

---

## 1. Color Token Contract (11 Semantic Roles)

Never hardcode theme colors inside `.svg.tpl` files. Use only these 11 placeholders:

| Token | Role | Tokyo Night default | Notes |
| :--- | :--- | :--- | :--- |
| `{{ icon_main }}` | Primary silhouette / accent (gradient start) | `#7aa2f7` | Used in **191/191** Papercraft & Arcade |
| `{{ icon_main_end }}` | Gradient end of `icon_main` | `#8faef6` | `mix(icon_main, icon_paper, 0.3)` |
| `{{ icon_mark }}` | Secondary focal accent (handles, cursors, beaks, ribbons) | `#bb9af7` | Violet in 245–290°, else amber, else vivid alt |
| `{{ icon_paper }}` | Bright cutout / foreground face / label layer | `#c0caf5` | Dark-mode: `bright_foreground`; light-mode: `background` |
| `{{ icon_body }}` | Container / terminal / app window fill | `#1a1b26` | Dark-mode: `background`; light-mode: slightly lifted `bg` |
| `{{ icon_edge }}` | Hairline border around dark windows / containers | `#414868` | Muted border (`stroke-width="3"` on `512×512`) |
| `{{ icon_ink }}` | Subtle dark neutral lines, inactive rows, muted glyphs | `#565f89` | Secondary UI detail inside windows |
| `{{ icon_shadow }}` | Hard flat drop shadow (Papercraft) & crisp outline (Arcade) | `#0e0e14` | Never blurred |
| `{{ icon_contrast }}` | Highest-contrast detail on `icon_paper` (e.g. eyes) | `#0e0e14` | Dark-mode: `icon_shadow`; light-mode: `foreground` |
| `{{ icon_red }}` | Rare semantic alert (used in 2/191) | `#f7768e` | Only when red is integral to the app's identity |
| `{{ icon_orange }}` | Rare semantic warm accent (used in 4/191) | `#eb927b` | Only when orange is integral to the app's identity |

### Minimal `diecut.toml` Rule
A shell or user only needs to supply a palette (either all 11 tokens explicitly, or core base roles — `background`, `foreground`, `accent`, etc. — deriving the rest using the formulas above). Unset keys fall back to the Tokyo Night defaults above.

---

## 2. Papercraft Style Spec

### Canvas & Structure
- **Canvas:** `width="512" height="512" viewBox="0 0 512 512"` (162/191 use this; always author new icons on `512×512`).
- **Required metadata:** `<title>` (app name) and `<desc>` (one-line plain description of the layered geometry).
- **Simplicity target:** median **20 lines** of clean SVG (range across reference set: 6–70). Prefer simple primitives (`<rect>`, `<circle>`, `<path>`, `<use>`).
- **Default gradient definition** (present in 189/191):
  ```xml
  <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
    <stop stop-color="{{ icon_main }}"/>
    <stop offset="1" stop-color="{{ icon_main_end }}"/>
  </linearGradient>
  ```
- **Framing / safe zone:** Keep the drawn silhouette centered with generous breathing room inside `512×512` (reference icons often wrap their artwork in `<g transform="translate(256 256) scale(1.2) translate(-256 -256)">` around content spanning roughly `x/y 76–436`, giving final visual coverage ~`40–472`, i.e., ~8–10% margin).

### Core Visual Signatures
1. **Hard flat offset shadows only — NO blur filters.**
   Duplicate the shape underneath with `fill="{{ icon_shadow }}"` shifted straight down by **6–10 units** on the `512×512` canvas (`translate(0 8)` is canonical — 105/191).
2. **Flat layered paper cutouts.**
   Depth comes purely from stacking solid fills (`icon_shadow` → `icon_body` / `icon_paper` → `url(#main)` / `icon_mark`) with crisp edges, not shading or textures.
3. **Generous rounding.**
   App windows and tiles use soft corners (`rx="22"`–`rx="26"`, inner cards/pills `rx="7"`–`rx="14"`).
4. **Bold, legible silhouettes.**
   Strip micro-text, noisy gradients, and tiny details that vanish at dock/launcher sizes (32–64px).
5. **No fragile SVG features.**
   Avoid `<filter>`, radial/mesh gradients, embedded `<style>` CSS, and avoid relying on `<clipPath>` or `<mask>` where a direct path works (Qt's SVG renderer clips inconsistently).

### The 3 Papercraft Archetypes

Choose the archetype that best matches the app's real identity (always inspect the app's real upstream logo first — never invent logos from memory):

1. **Bare Mark** *(e.g. `firefox`, `docker`, `bitwarden`, `antigravity`, `gemini`)*
   - The app's recognizable silhouette alone on the transparent canvas.
   - 2 layers: `<use href="#logo" fill="{{ icon_shadow }}" transform="translate(0 8)"/>` + `<use href="#logo" fill="url(#main)"/>` (scaled equivalently if inside a transformed `<g>`).
   - Use when the mark itself is iconic and clean.

2. **App Window / Terminal Card** *(e.g. `Alacritty`, `com.mitchellh.ghostty`, `btop`, `omayt`)*
   - Base card: `<rect x="84" y="84" width="344" height="344" rx="26">` (or `76, 92, 360×328, rx="22"` for landscape windows).
   - Hard shadow copy (`fill="{{ icon_shadow }}"`, `translate(0 8)`).
   - Foreground card (`fill="{{ icon_body }}"`, `stroke="{{ icon_edge }}"`, `stroke-width="3"`).
   - Inner mark in `url(#main)` (with optional `{{ icon_mark }}` cutout/accent and `{{ icon_ink }}` muted UI bars), each key piece getting its own small hard shadow.
   - Use for terminals, TUIs, monitors, editors, and system utilities whose raw glyph feels too thin on its own.

3. **Layered Cutout / Tile** *(e.g. `yazi`, `google-drive`, `helium-browser`, `rocks.koreader.KOReader`)*
   - Multi-part recognizable object or rounded badge built from 3–6 distinct paper pieces (`icon_paper`, `url(#main)`, `icon_mark`, `icon_contrast`).
   - Each stacked layer casts its own `8–10` unit downward `icon_shadow`.
   - Use for mascots, books/readers, multi-ribbon marks, browsers, and distinctive tools.

---

## 3. Arcade Style Spec

### Active `diecut-arcade` baseline (`24×24` borderless)
- **Canvas:** `width="512" height="512" viewBox="0 0 512 512" shape-rendering="crispEdges"`.
- **Exact pixel grid:** **24 × 24 grid of 20-unit pixels** (`24 × 20 = 480`), centered with a **16-unit margin** on all sides (`16 + 480 + 16 = 512`).
  - Pixel `(col, row)` for `0 ≤ col, row < 24` sits at `x = 16 + col * 20`, `y = 16 + row * 20`.
  - Fine-detail handcrafted overrides (monogram cards, folder emblems, file-type glyphs) may remain on the **32 × 32 grid of 15-unit pixels** (`16 + col * 15`, `16 + row * 15`) when `24×24` would blur letterforms or small emblems.
- **Borderless by default:** Silhouettes sit directly on the canvas with no outer `icon_shadow` border (pass `--outline` to [`build_arcade.py`](docs/reference.md#build_arcadepy) only when a 1px outline is explicitly requested).
- **Structure & seam prevention:** Group all pixels of the same color into a **single `<path>`** of `M<x> <y>h<w>v15h-<w>z` subpaths, with `fill="{{ icon_* }}" stroke="{{ icon_* }}"` (hairline same-color stroke prevents anti-aliasing gaps between adjacent cells).
- **Flat fills:** Use solid `{{ icon_main }}`, `{{ icon_main_end }}`, `{{ icon_body }}`, `{{ icon_paper }}`, `{{ icon_mark }}`, `{{ icon_edge }}`, and `{{ icon_contrast }}`.
- **Folder emblems:** Use `{{ icon_edge }}` on `places/` folders for crisp, subtle contrast.
- **Legibility rule:** Deliberately place pixels for eyes, prompts, crescent tips, and thin strokes so silhouettes stay unmistakable at launcher sizes (32–64px).

<details>
<summary>Upstream Omarchy reference baseline (16×16 with outline)</summary>

The upstream `reference/*/arcade/` templates use a **16 × 16 grid of 28-unit pixels** (`32 + col * 28`, `32 + row * 28`) with a 1px `icon_edge` / `icon_shadow` outline. `diecut.py` skips `reference/*/arcade/` by default so `diecut-arcade` stays on its borderless `24×24` baseline.

</details>

---

## 4. Authoring Workflow for New Icons

1. **Get ground truth first.** Locate the app's real icon SVG/PNG (installed under `/usr/share/icons/`, `/usr/share/pixmaps/`, Flatpak exports, or upstream repo) and confirm the exact `Icon=` key from its `.desktop` file.
2. **Design Papercraft first.** Pick one of the 3 archetypes, trace/simplify to clean flat geometry on `512×512`, assign tokens from Section 1, add hard `icon_shadow` offsets, keep XML minimal and Qt-safe.
3. **Design Arcade on the 24×24 borderless grid.** Translate the same silhouette and token assignment onto the `24×24` (`20`-unit) pixel grid with deliberate detail placement and no outer `icon_shadow` border (use `32×32` only when fine monograms or small emblems lose legibility at `24×24`).
4. **Visually QA before keeping.** Render both SVGs via `rsvg-convert` at `16`, `24`, `48`, `64`, and `128px` on **both dark (`#1a1b26`) and light (`#e8eaf6`) backgrounds** (and test with a second non-Tokyo-Night palette to catch contrast bugs or hardcoded hex leaks).
5. **No hardcoded hex colors.** Lint every `.svg.tpl` to reject any `#...` color literal (except inside gradient-free neutral masks if ever needed — prefer zero literals).
