<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>CachyOS Hello</title>
  <desc>CachyOS's faceted origami C mark with three floating dots and hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <g id="cachy-c">
      <path d="M 140 94 H 346 L 294 182 H 184 L 138 262 L 185 344 H 400 L 348 434 H 140 L 40 262 Z"/>
      <circle cx="426" cy="284" r="34"/>
      <circle cx="386" cy="188" r="24"/>
      <circle cx="426" cy="108" r="14"/>
    </g>
  </defs>
  <g transform="translate(256 256) scale(1.04) translate(-256 -262)">
    <use href="#cachy-c" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <!-- Faceted C planes -->
    <path d="M 140 94 H 346 L 294 182 H 184 Z" fill="{{ icon_main_end }}"/>
    <path d="M 140 94 L 184 182 L 138 262 L 40 262 Z" fill="url(#main)"/>
    <path d="M 40 262 L 138 262 L 185 344 L 140 434 Z" fill="{{ icon_edge }}"/>
    <path d="M 185 344 H 400 L 348 434 H 140 Z" fill="url(#main)"/>
    <!-- Subtle inner fold triangle -->
    <path d="M 140 94 L 294 182 H 184 Z" fill="{{ icon_paper }}" opacity="0.45"/>
    <path d="M 185 344 L 348 434 L 400 344 Z" fill="{{ icon_paper }}" opacity="0.35"/>
    <!-- Floating dots -->
    <circle cx="426" cy="284" r="34" fill="{{ icon_mark }}"/>
    <circle cx="386" cy="188" r="24" fill="{{ icon_main_end }}"/>
    <circle cx="426" cy="108" r="14" fill="{{ icon_paper }}"/>
  </g>
</svg>
