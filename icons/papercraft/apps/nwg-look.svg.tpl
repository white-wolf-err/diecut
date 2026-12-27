<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>GTK Settings (nwg-look)</title>
  <desc>A rounded window outline crossed by a diagonal magic wand with a five-point star, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="win" fill-rule="evenodd"
          d="M 110 86 H 386 A 56 56 0 0 1 442 142 V 338 A 56 56 0 0 1 386 394 H 110 A 56 56 0 0 1 54 338 V 142 A 56 56 0 0 1 110 86 Z
             M 118 142 A 14 14 0 0 0 104 156 V 324 A 14 14 0 0 0 118 338 H 378 A 14 14 0 0 0 392 324 V 156 A 14 14 0 0 0 378 142 Z"/>
    <path id="wand" d="M 294 276 L 322 248 L 456 382 L 428 410 Z"/>
    <path id="star" d="M 296 168 L 316 226 L 376 226 L 328 262 L 346 320 L 296 284 L 246 320 L 264 262 L 216 226 L 276 226 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.04) translate(-256 -248)">
    <use href="#win" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <use href="#win" fill="url(#main)"/>
    <circle cx="384" cy="128" r="18" fill="{{ icon_paper }}"/>
    <!-- Wand + star -->
    <use href="#wand" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <use href="#wand" fill="{{ icon_paper }}"/>
    <use href="#star" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <use href="#star" fill="{{ icon_mark }}"/>
  </g>
</svg>
