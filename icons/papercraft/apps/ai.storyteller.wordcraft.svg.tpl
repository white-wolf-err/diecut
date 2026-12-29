<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>WordCraft</title>
  <desc>Rounded blue squircle with a tilted document page and pencil.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <rect id="tile" x="48" y="44" width="416" height="416" rx="92"/>
  </defs>
  <use href="#tile" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
  <use href="#tile" fill="url(#main)"/>
  <g>
    <g transform="rotate(-6 244 252)">
      <path d="M 150 112 L 296 112 L 352 168 L 352 388 L 150 388 Z" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.28"/>
      <path d="M 150 112 L 296 112 L 352 168 L 352 388 L 150 388 Z" fill="{{ icon_paper }}" stroke="{{ icon_contrast }}" stroke-width="13" stroke-linejoin="round"/>
      <path d="M 296 112 V 168 H 352 Z" fill="{{ icon_contrast }}"/>
      <path d="M 192 206 H 302 M 192 252 H 310 M 192 298 H 274 M 192 344 H 248" stroke="{{ icon_contrast }}" stroke-width="15" stroke-linecap="round"/>
    </g>
    <g transform="rotate(42 332 326)">
      <rect x="314" y="250" width="36" height="116" rx="6" fill="{{ icon_contrast }}"/>
      <path d="M 314 366 L 332 404 L 350 366 Z" fill="{{ icon_orange }}"/>
    </g>
  </g>
</svg>
