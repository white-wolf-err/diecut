<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Swash</title>
  <desc>Swash's bold sweeping brush-stroke S with crisp corner crop brackets and no dark background tile.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_mark }}"/>
    </linearGradient>
    <g id="brackets" fill="none" stroke-width="26" stroke-linecap="round" stroke-linejoin="round">
      <path d="M 76 176 V 76 H 176"/>
      <path d="M 436 336 V 436 H 336"/>
    </g>
    <path id="swoosh"
          d="M 358 118 C 292 94 188 116 158 182 C 132 240 180 272 248 290
             C 306 306 322 328 304 356 C 282 390 216 392 150 360
             C 190 426 300 440 352 382 C 398 332 376 262 288 238
             C 230 222 216 196 232 174 C 252 146 308 142 358 158 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.0) translate(-256 -256)">
    <use href="#brackets" stroke="{{ icon_shadow }}" transform="translate(0 12)"/>
    <use href="#brackets" stroke="{{ icon_paper }}"/>
    <use href="#swoosh" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <use href="#swoosh" fill="url(#main)"/>
  </g>
</svg>
