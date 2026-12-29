<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>GridCraft</title>
  <desc>Rounded blue squircle with a slightly tilted spreadsheet grid sheet.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <rect id="tile" x="48" y="44" width="416" height="416" rx="92"/>
  </defs>
  <use href="#tile" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
  <use href="#tile" fill="url(#main)"/>
  <g transform="rotate(-6 256 256)">
    <path d="M 148 112 L 306 112 L 368 174 L 368 394 L 148 394 Z" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.28"/>
    <path d="M 148 112 L 306 112 L 368 174 L 368 394 L 148 394 Z" fill="{{ icon_paper }}" stroke="{{ icon_contrast }}" stroke-width="13" stroke-linejoin="round"/>
    <path d="M 306 112 V 174 H 368" fill="{{ icon_edge }}" stroke="{{ icon_contrast }}" stroke-width="11" stroke-linejoin="round"/>
    <rect x="156" y="196" width="204" height="36" fill="{{ icon_contrast }}"/>
    <path d="M 156 272 H 360 M 156 314 H 360 M 156 354 H 360 M 224 196 V 390 M 292 196 V 390" stroke="{{ icon_contrast }}" stroke-width="10"/>
  </g>
</svg>
