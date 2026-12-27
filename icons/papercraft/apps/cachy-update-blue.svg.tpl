<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Cachy-Update</title>
  <desc>CachyOS's faceted C with a circular checkmark badge and hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="cachy-c" d="M 142 86 H 348 L 296 174 H 186 L 140 254 L 187 336 H 396 L 344 426 H 142 L 42 254 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.04) translate(-256 -256)">
    <use href="#cachy-c" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <path d="M 142 86 H 348 L 296 174 H 186 Z" fill="{{ icon_main_end }}"/>
    <path d="M 142 86 L 186 174 L 140 254 L 42 254 Z" fill="url(#main)"/>
    <path d="M 42 254 L 140 254 L 187 336 L 142 426 Z" fill="{{ icon_edge }}"/>
    <path d="M 187 336 H 396 L 344 426 H 142 Z" fill="url(#main)"/>
    <path d="M 142 86 L 296 174 H 186 Z" fill="{{ icon_paper }}" opacity="0.45"/>
    <!-- Checkmark badge -->
    <circle cx="352" cy="346" r="108" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <circle cx="352" cy="346" r="108" fill="{{ icon_body }}"/>
    <circle cx="352" cy="346" r="90" fill="{{ icon_mark }}"/>
    <path d="M 304 348 L 336 380 L 402 314" fill="none" stroke="{{ icon_contrast }}" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</svg>
