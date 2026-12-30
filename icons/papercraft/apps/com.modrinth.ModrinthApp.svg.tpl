<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Modrinth App</title>
  <desc>Dark circular badge with iconic segmented Modrinth maze ring and diagonal wrench.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <defs>
    <circle id="disc" cx="256" cy="252" r="204"/>
  </defs>
  <use href="#disc" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
  <use href="#disc" fill="{{ icon_body }}"/>
  <path d="M 256 80 A 172 172 0 1 1 112 346" fill="none" stroke="url(#main)" stroke-width="34" stroke-linecap="round"/>
  <path d="M 256 146 A 106 106 0 1 0 362 252" fill="none" stroke="url(#main)" stroke-width="28" stroke-linecap="round"/>
  <path d="M 192 292 L 296 188 L 328 220 L 224 324 Z" fill="{{ icon_main_end }}"/>
  <circle cx="298" cy="206" r="44" fill="url(#main)"/>
  <path d="M 304 176 L 344 176 L 328 212 L 294 202 Z" fill="{{ icon_body }}"/>
</svg>
