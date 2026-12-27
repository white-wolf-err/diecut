<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>CachyOS Package Installer</title>
  <desc>Three angled isometric folded layers forming a cube package, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="top-slice" d="M 256 58 L 414 148 L 336 226 L 178 136 Z"/>
    <path id="mid-slice" d="M 102 204 L 182 146 L 332 232 L 252 292 Z"/>
    <path id="bot-slice" d="M 102 314 L 256 226 L 414 316 L 256 454 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.06) translate(-256 -256)">
    <!-- Bottom isometric layer -->
    <path d="M 98 308 L 256 400 L 414 308 L 414 354 L 256 446 L 98 354 Z" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <path d="M 98 308 L 256 400 V 446 L 98 354 Z" fill="{{ icon_edge }}"/>
    <path d="M 414 308 L 256 400 V 446 L 414 354 Z" fill="url(#main)"/>
    <!-- Right front face -->
    <path d="M 256 276 L 414 184 L 414 308 L 256 400 Z" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <path d="M 256 276 L 414 184 L 414 308 L 256 400 Z" fill="url(#main)"/>
    <!-- Left front face -->
    <path d="M 98 184 L 256 276 L 256 400 L 98 308 Z" fill="{{ icon_body }}"/>
    <!-- Floating top slice (lid open diagonally like cachyos-pi) -->
    <path d="M 98 158 L 256 66 L 414 158 L 256 250 Z" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <path d="M 98 158 L 256 66 L 414 158 L 256 250 Z" fill="{{ icon_paper }}"/>
    <path d="M 164 158 L 256 105 L 348 158 L 256 211 Z" fill="{{ icon_mark }}"/>
  </g>
</svg>
