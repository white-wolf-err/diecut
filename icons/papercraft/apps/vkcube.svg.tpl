<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Vulkan Cube</title>
  <desc>An isometric 3D cube with a bold V emblem on its front edge, with hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="cube" d="M 256 54 L 434 156 V 356 L 256 458 L 78 356 V 156 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.04) translate(-256 -256)">
    <use href="#cube" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <!-- Top, left, right faces -->
    <path d="M 256 54 L 434 156 L 256 258 L 78 156 Z" fill="{{ icon_paper }}"/>
    <path d="M 78 156 L 256 258 V 458 L 78 356 Z" fill="{{ icon_edge }}"/>
    <path d="M 434 156 L 256 258 V 458 L 434 356 Z" fill="url(#main)"/>
    <!-- Crisp Vulkan V chevron across the top face -->
    <path d="M 182 138 L 256 184 L 330 138" fill="none" stroke="{{ icon_mark }}" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</svg>
