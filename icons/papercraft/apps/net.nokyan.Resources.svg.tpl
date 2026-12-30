<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Resources</title>
  <desc>Rounded speedometer gauge with dial ticks and angled needle.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g>
    <path d="M 76 348 A 188 188 0 1 1 436 348 L 404 416 C 398 430 384 438 368 438 H 144 C 128 438 114 430 108 416 Z" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <path d="M 76 348 A 188 188 0 1 1 436 348 L 404 416 C 398 430 384 438 368 438 H 144 C 128 438 114 430 108 416 Z" fill="{{ icon_paper }}"/>
    <path d="M 116 320 A 144 144 0 1 1 396 320 Z" fill="{{ icon_body }}"/>
    <path d="M 134 316 A 124 124 0 0 1 318 192" fill="none" stroke="url(#main)" stroke-width="26" stroke-linecap="round"/>
    <path d="M 332 204 A 124 124 0 0 1 378 316" fill="none" stroke="{{ icon_mark }}" stroke-width="26" stroke-linecap="round"/>
    <line x1="256" y1="318" x2="342" y2="210" stroke="{{ icon_orange }}" stroke-width="18" stroke-linecap="round"/>
    <circle cx="256" cy="318" r="24" fill="{{ icon_paper }}"/>
    <circle cx="152" cy="396" r="14" fill="{{ icon_ink }}"/>
    <circle cx="192" cy="396" r="14" fill="{{ icon_ink }}"/>
  </g>
</svg>
