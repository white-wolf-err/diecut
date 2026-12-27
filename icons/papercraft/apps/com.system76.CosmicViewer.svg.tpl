<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>COSMIC Viewer</title>
  <desc>A framed night-sky landscape with layered mountains, stars, and a ringed planet, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <rect id="outer" x="66" y="76" width="380" height="360" rx="44"/>
  </defs>
  <g transform="translate(256 256) scale(1.04) translate(-256 -256)">
    <use href="#outer" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <use href="#outer" fill="{{ icon_paper }}"/>
    <rect x="98" y="108" width="316" height="296" rx="22" fill="{{ icon_body }}"/>
    <!-- Stars -->
    <circle cx="348" cy="156" r="8" fill="{{ icon_paper }}"/>
    <circle cx="380" cy="192" r="5" fill="{{ icon_paper }}"/>
    <circle cx="312" cy="190" r="4" fill="{{ icon_main_end }}"/>
    <!-- Ringed Saturn planet -->
    <ellipse cx="196" cy="186" rx="70" ry="18" transform="rotate(-22 196 186)" fill="none" stroke="{{ icon_paper }}" stroke-width="10"/>
    <circle cx="196" cy="186" r="38" fill="{{ icon_mark }}"/>
    <path d="M 131 212 A 70 18 -22 0 0 261 160" fill="none" stroke="{{ icon_paper }}" stroke-width="10" stroke-linecap="round"/>
    <!-- Back & front mountains (clamped inside inner rounded box without clipPath) -->
    <path d="M 98 358 L 194 252 L 298 368 H 98 Z" fill="{{ icon_edge }}"/>
    <path d="M 176 404 L 310 262 L 414 366 V 382 A 22 22 0 0 1 392 404 Z" fill="url(#main)"/>
    <path d="M 98 358 L 194 252 L 266 332 L 210 404 H 120 A 22 22 0 0 1 98 382 Z" fill="{{ icon_main_end }}" opacity="0.65"/>
  </g>
</svg>
