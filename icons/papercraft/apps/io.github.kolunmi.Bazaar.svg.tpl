<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Bazaar</title>
  <desc>Market stall icon with striped awning and colorful app shapes inside.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g>
    <rect x="92" y="182" width="328" height="236" rx="28" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <rect x="92" y="182" width="328" height="236" rx="28" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="8"/>
    <path d="M 218 232 L 152 356 L 284 356 Z" fill="{{ icon_orange }}"/>
    <circle cx="316" cy="306" r="56" fill="{{ icon_mark }}"/>
    <rect x="200" y="316" width="128" height="58" rx="14" fill="url(#main)" opacity="0.9"/>
    <rect x="64" y="88" width="384" height="106" rx="22" fill="{{ icon_paper }}"/>
    <path d="M 122 88 H 188 V 194 H 122 Z M 256 88 H 322 V 194 H 256 Z M 388 88 H 426 A 22 22 0 0 1 448 110 V 172 A 22 22 0 0 1 426 194 H 388 Z" fill="url(#main)"/>
  </g>
</svg>
