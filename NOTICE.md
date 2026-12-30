# Third-Party Notices & Attribution

`diecut` is licensed under the **GNU General Public License v3.0 or later** (`GPL-3.0-or-later`). See [LICENSE](LICENSE) for the full license text.

This repository incorporates or builds upon the works listed below.

---

## 1. Omarchy (`omacom/omarchy`) — MIT License

The 11-token `{{ icon_* }}` template contract, the baseline art-direction notes in [DESIGN.md](DESIGN.md), the palette derivation logic in [diecut.py](diecut.py), the Brave lion path reused in [icons/papercraft/places/folder-brave.svg.tpl](icons/papercraft/places/folder-brave.svg.tpl), and the optional `reference/omarchy/` app templates bundled in prebuilt release archives originate from or are adapted from [omacom/omarchy](https://github.com/omacom/omarchy).

```text
MIT License

Copyright (c) David Heinemeier Hansson

Permission is hereby granted, free of charge, to any person obtaining
a copy of this software and associated documentation files (the
"Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish,
distribute, sublicense, and/or sell copies of the Software, and to
permit persons to whom the Software is furnished to do so, subject to
the following conditions:

The above copyright notice and this permission notice shall be
included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```

---

## 2. Papirus Icon Theme (`PapirusDevelopmentTeam/papirus-icon-theme`) — GPL-3.0

[manifests/papirus-links.json](manifests/papirus-links.json) maps icon symlink aliases derived from [Papirus Icon Theme](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme) (GPL-3.0). [convert_papirus.py](convert_papirus.py) optionally converts a locally installed Papirus `64x64` icon set into the git-ignored `generated/papercraft/` directory, and the default `inherits` list falls back to `Papirus-Dark`.

---

## 3. `sabb4th/omarchy-icons` — Local Reference Only

[sabb4th/omarchy-icons](https://github.com/sabb4th/omarchy-icons) does not publish a license file. It is **not** committed, vendored, built by `diecut.py` / `build_arcade.py` / `package_release.py`, or redistributed in release archives; `reference/` is git-ignored.

---

## 4. ArtCraft Suite (`storytold/*`) — MIT OR Apache-2.0

The official ArtCraft app icons re-tokenized into `icons/papercraft/apps/ai.storyteller.*.svg.tpl` (`anicraft`, `artcraft-launcher`, `designcraft`, `effectcraft`, `figcraft`, `filmcraft`, `fontcraft`, `gridcraft`, `lightcraft`, `loopcraft`, `materialcraft`, `pdfcraft`, `photocraft`, `soundcraft`, `texturecraft`, `vectorcraft`, `wordcraft`) and their `24×24` / `32×32` Arcade derivatives originate from the respective [storytold](https://github.com/storytold) repositories, which license those icons under `MIT OR Apache-2.0`. Used here under the MIT option:

```text
MIT License

Copyright (c) 2026 ArtCraft Team and the respective storytold app contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 5. Application Logos & Trademarks

Icons under [icons/](icons/) depict third-party applications, projects, and file formats (including Adobe Creative Cloud apps such as Acrobat, After Effects, Animate, Audition, Bridge, Character Animator, Dimension, Dreamweaver, Fresco, Illustrator, InCopy, InDesign, Lightroom, Media Encoder, Photoshop, Premiere Pro/Rush, and XD; Alacritty; ArtCraft Suite apps including PdfCraft, ArtCraft Launcher, and companion Craft apps; Brave; btop; CachyOS; COSMIC; Ghostty; Helium; iLoader; KDE/Ark; Kitty; KOReader; Limine; LocalSend; Luciole; mpv; Noctalia; nwg-look; Omayt; Opera; Opera GX; PulseEffects/Easy Effects; qView; Shelly; Swash; VS Code; Vulkan; Yazi; Zathura; Rust; and C++) solely for desktop identification. All trademarks, logos, and brand names belong to their respective owners and are not covered by this repository's copyright license.
