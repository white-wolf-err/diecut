<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>CachyOS Kernel Manager</title>
  <desc>A bold letter K fused with a half-cogwheel gear and floating core dot, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <g id="km">
      <!-- Vertical K stem -->
      <rect x="108" y="64" width="66" height="384" rx="16"/>
      <!-- K diagonal legs -->
      <path d="M 156 238 L 316 64 H 386 L 222 256 L 386 448 H 316 L 156 274 Z"/>
      <!-- Half-gear outer teeth peeking right -->
      <rect x="266" y="136" width="84" height="44" rx="10" transform="rotate(-45 308 158)"/>
      <rect x="266" y="332" width="84" height="44" rx="10" transform="rotate(45 308 354)"/>
    </g>
  </defs>
  <g transform="translate(256 256) scale(1.04) translate(-256 -256)">
    <use href="#km" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <use href="#km" fill="url(#main)"/>
    <circle cx="352" cy="256" r="56" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <circle cx="352" cy="256" r="56" fill="{{ icon_mark }}"/>
  </g>
</svg>
