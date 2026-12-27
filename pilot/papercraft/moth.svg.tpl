<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Moth</title>
  <desc>A symmetric luna moth in layered paper cutouts: back wings, forewings, pale body, antennae, and moon spots, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="hindwings"
          d="M256 266 C206 254 128 272 114 334 C104 378 136 410 176 402
             C186 424 196 444 210 454 C218 424 226 392 238 362 L256 350
             L274 362 C286 392 294 424 302 454 C316 444 326 424 336 402
             C376 410 408 378 398 334 C384 272 306 254 256 266 Z"/>
    <path id="forewings"
          d="M256 202 C194 128 96 106 54 148 C34 168 44 214 78 242
             C122 278 188 292 256 276
             C324 292 390 278 434 242 C468 214 478 168 458 148
             C416 106 318 128 256 202 Z"/>
    <path id="thorax"
          d="M256 132 C232 132 222 152 226 178 C222 226 226 312 256 356
             C286 312 290 226 286 178 C290 152 280 132 256 132 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.06) translate(-256 -258)">
    <!-- Antennae -->
    <path d="M242 142 C226 102 198 78 166 74" fill="none" stroke="{{ icon_mark }}" stroke-width="15" stroke-linecap="round"/>
    <path d="M270 142 C286 102 314 78 346 74" fill="none" stroke="{{ icon_mark }}" stroke-width="15" stroke-linecap="round"/>
    <!-- Hindwings -->
    <use href="#hindwings" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <use href="#hindwings" fill="{{ icon_mark }}"/>
    <!-- Forewings -->
    <use href="#forewings" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <use href="#forewings" fill="url(#main)"/>
    <!-- Wing eyespots -->
    <circle cx="136" cy="186" r="24" fill="{{ icon_paper }}"/>
    <circle cx="136" cy="186" r="11" fill="{{ icon_contrast }}"/>
    <circle cx="376" cy="186" r="24" fill="{{ icon_paper }}"/>
    <circle cx="376" cy="186" r="11" fill="{{ icon_contrast }}"/>
    <!-- Body -->
    <use href="#thorax" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <use href="#thorax" fill="{{ icon_paper }}"/>
    <!-- Tiny eyes -->
    <circle cx="242" cy="158" r="7" fill="{{ icon_contrast }}"/>
    <circle cx="270" cy="158" r="7" fill="{{ icon_contrast }}"/>
  </g>
</svg>
