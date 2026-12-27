<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Vulkan Cube PP</title>
  <desc>An isometric 3D cube with a floating horizontal ++ badge and hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="cube" d="M 244 48 L 422 150 V 350 L 244 452 L 66 350 V 150 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.02) translate(-256 -256)">
    <use href="#cube" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <path d="M 244 48 L 422 150 L 244 252 L 66 150 Z" fill="{{ icon_paper }}"/>
    <path d="M 66 150 L 244 252 V 452 L 66 350 Z" fill="{{ icon_edge }}"/>
    <path d="M 422 150 L 244 252 V 452 L 422 350 Z" fill="url(#main)"/>
    <path d="M 170 132 L 244 178 L 318 132" fill="none" stroke="{{ icon_mark }}" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>
    <!-- Floating ++ pill badge -->
    <rect x="274" y="314" width="186" height="114" rx="34" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <rect x="274" y="314" width="186" height="114" rx="34" fill="{{ icon_body }}"/>
    <rect x="288" y="328" width="158" height="86" rx="24" fill="{{ icon_mark }}"/>
    <path d="M 326 346 H 346 V 361 H 361 V 381 H 346 V 396 H 326 V 381 H 311 V 361 H 326 Z" fill="{{ icon_contrast }}"/>
    <path d="M 388 346 H 408 V 361 H 423 V 381 H 408 V 396 H 388 V 381 H 373 V 361 H 388 Z" fill="{{ icon_contrast }}"/>
  </g>
</svg>
