<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Luciole</title>
  <desc>Luciole's folded folder with a glowing firefly perched on the front corner, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="back-tab" d="M 52 138 C 52 110 74 88 102 88 H 208 C 228 88 242 96 256 112 L 280 138 C 288 147 298 150 312 150 H 416 C 446 150 468 172 468 202 V 390 H 52 Z"/>
    <path id="front-flap" d="M 52 292 C 88 214 148 176 234 176 H 418 C 448 176 468 198 468 226 V 388 C 468 416 446 438 418 438 H 102 C 74 438 52 416 52 388 Z"/>
    <path id="wing-back" d="M 336 274 C 374 220 422 200 448 220 C 464 234 456 274 418 304 C 386 328 352 324 336 300 Z"/>
    <path id="wing-left" d="M 314 282 C 254 242 204 236 184 260 C 166 282 190 322 236 336 C 276 348 310 330 318 300 Z"/>
    <path id="wing-right" d="M 342 308 C 398 302 448 320 456 350 C 462 374 432 394 390 384 C 354 374 334 344 334 320 Z"/>
  </defs>
  <!-- Folder shadow & back tab -->
  <use href="#front-flap" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
  <use href="#back-tab" fill="{{ icon_paper }}"/>
  <path d="M 52 292 C 66 234 106 186 176 176 H 418 C 448 176 468 198 468 226 V 260 H 52 Z" fill="{{ icon_edge }}"/>
  <use href="#front-flap" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="5"/>
  <!-- Soft warm cutout halo under firefly tail -->
  <circle cx="312" cy="402" r="46" fill="{{ icon_orange }}" opacity="0.22"/>
  <!-- Firefly abdomen (glowing tail) -->
  <g transform="translate(314 344) rotate(14)">
    <ellipse cx="0" cy="46" rx="22" ry="44" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <ellipse cx="0" cy="46" rx="22" ry="44" fill="{{ icon_orange }}"/>
    <ellipse cx="0" cy="56" rx="13" ry="26" fill="{{ icon_paper }}"/>
  </g>
  <!-- Firefly layered paper wings -->
  <use href="#wing-back" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
  <use href="#wing-back" fill="{{ icon_mark }}"/>
  <use href="#wing-left" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
  <use href="#wing-left" fill="{{ icon_paper }}"/>
  <use href="#wing-right" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
  <use href="#wing-right" fill="url(#main)"/>
  <!-- Thorax, head & antennae -->
  <path d="M 326 244 C 314 218 298 202 280 198" fill="none" stroke="{{ icon_paper }}" stroke-width="8" stroke-linecap="round"/>
  <path d="M 348 242 C 362 214 378 198 398 194" fill="none" stroke="{{ icon_paper }}" stroke-width="8" stroke-linecap="round"/>
  <ellipse cx="332" cy="296" rx="22" ry="30" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
  <ellipse cx="332" cy="296" rx="22" ry="30" fill="{{ icon_main }}"/>
  <circle cx="338" cy="260" r="24" fill="{{ icon_shadow }}" transform="translate(0 7)"/>
  <circle cx="338" cy="260" r="24" fill="{{ icon_edge }}"/>
  <circle cx="330" cy="256" r="5" fill="{{ icon_paper }}"/>
  <circle cx="348" cy="256" r="5" fill="{{ icon_paper }}"/>
</svg>
