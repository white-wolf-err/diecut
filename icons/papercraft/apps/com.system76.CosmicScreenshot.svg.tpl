<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>COSMIC Screenshot</title>
  <desc>A dark capture frame with dashed selection corners and a camera cutout, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <rect id="frame" x="62" y="96" width="388" height="288" rx="34"/>
  </defs>
  <g transform="translate(256 256) scale(1.06) translate(-256 -248)">
    <use href="#frame" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <use href="#frame" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="4"/>
    <!-- Dashed capture border -->
    <g fill="{{ icon_mark }}">
      <path d="M 102 184 V 136 H 158 V 158 H 124 V 184 Z"/>
      <rect x="184" y="136" width="66" height="22" rx="11"/>
      <rect x="274" y="136" width="66" height="22" rx="11"/>
      <path d="M 366 136 H 410 V 184 H 388 V 158 H 366 Z"/>
      <rect x="102" y="210" width="22" height="58" rx="11"/>
      <path d="M 102 292 H 124 V 322 H 158 V 344 H 102 Z"/>
    </g>
    <!-- Camera body -->
    <g>
      <path d="M 224 236 L 244 206 H 336 L 356 236 H 412 A 28 28 0 0 1 440 264 V 376 A 28 28 0 0 1 412 404 H 188 A 28 28 0 0 1 160 376 V 264 A 28 28 0 0 1 188 236 Z" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
      <path d="M 224 236 L 244 206 H 336 L 356 236 H 412 A 28 28 0 0 1 440 264 V 376 A 28 28 0 0 1 412 404 H 188 A 28 28 0 0 1 160 376 V 264 A 28 28 0 0 1 188 236 Z" fill="url(#main)"/>
      <circle cx="300" cy="318" r="56" fill="{{ icon_body }}"/>
      <circle cx="300" cy="318" r="36" fill="{{ icon_paper }}"/>
      <circle cx="300" cy="318" r="20" fill="{{ icon_contrast }}"/>
    </g>
  </g>
</svg>
