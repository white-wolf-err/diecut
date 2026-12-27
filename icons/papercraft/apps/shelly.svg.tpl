<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Shelly</title>
  <desc>An open paper package box with a scalloped seashell rising out of it, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="shell"
          d="M 256 62 C 166 62 110 120 124 198 L 194 278 H 318 L 388 198 C 402 120 346 62 256 62 Z"/>
    <path id="box-base" d="M 150 286 L 256 332 L 362 286 V 408 L 256 458 L 150 408 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.04) translate(-256 -260)">
    <!-- Back box flaps -->
    <path d="M 150 286 L 116 244 L 218 226 L 256 266 Z" fill="{{ icon_ink }}"/>
    <path d="M 362 286 L 396 244 L 294 226 L 256 266 Z" fill="{{ icon_ink }}"/>
    <path d="M 150 286 L 256 246 L 362 286 L 256 332 Z" fill="{{ icon_body }}"/>
    <!-- Scalloped seashell -->
    <use href="#shell" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <use href="#shell" fill="{{ icon_paper }}"/>
    <!-- Shell fan ribs -->
    <g stroke="{{ icon_main }}" stroke-width="11" stroke-linecap="round">
      <line x1="256" y1="266" x2="256" y2="86"/>
      <line x1="242" y1="266" x2="196" y2="96"/>
      <line x1="270" y1="266" x2="316" y2="96"/>
      <line x1="226" y1="266" x2="148" y2="142"/>
      <line x1="286" y1="266" x2="364" y2="142"/>
    </g>
    <!-- Front box body -->
    <use href="#box-base" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <path d="M 150 286 L 256 332 V 458 L 150 408 Z" fill="{{ icon_edge }}"/>
    <path d="M 362 286 L 256 332 V 458 L 362 408 Z" fill="url(#main)"/>
    <!-- Front folded flaps -->
    <path d="M 150 286 L 106 322 L 210 368 L 256 332 Z" fill="{{ icon_mark }}"/>
    <path d="M 362 286 L 406 322 L 302 368 L 256 332 Z" fill="{{ icon_main_end }}"/>
  </g>
</svg>
