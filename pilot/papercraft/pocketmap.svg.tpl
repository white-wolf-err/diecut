<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>PocketMap</title>
  <desc>A three-panel folded paper map with a trail line and a floating location pin, each with a hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="panel-l" d="M56 154 L184 114 V386 L56 426 Z"/>
    <path id="panel-m" d="M184 114 L328 158 V430 L184 386 Z"/>
    <path id="panel-r" d="M328 158 L456 118 V390 L328 430 Z"/>
    <path id="pin" fill-rule="evenodd"
          d="M256 62 C202 62 162 102 162 154 C162 220 256 306 256 306
             C256 306 350 220 350 154 C350 102 310 62 256 62 Z
             M256 118 A36 36 0 1 0 256 190 A36 36 0 1 0 256 118 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.04) translate(-256 -248)">
    <!-- Folded map shadow -->
    <path d="M56 154 L184 114 L328 158 L456 118 V390 L328 430 L184 386 L56 426 Z" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <!-- Three paper panels -->
    <use href="#panel-l" fill="{{ icon_paper }}"/>
    <use href="#panel-m" fill="{{ icon_body }}"/>
    <use href="#panel-r" fill="url(#main)"/>
    <!-- Trail line across folds -->
    <path d="M98 338 C134 294 152 292 184 274" fill="none" stroke="{{ icon_main }}" stroke-width="16" stroke-linecap="round"/>
    <path d="M184 274 C228 250 278 308 328 292" fill="none" stroke="{{ icon_paper }}" stroke-width="16" stroke-linecap="round"/>
    <path d="M328 292 C368 278 386 240 416 216" fill="none" stroke="{{ icon_paper }}" stroke-width="16" stroke-linecap="round"/>
    <!-- Floating map pin -->
    <use href="#pin" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <use href="#pin" fill="{{ icon_mark }}"/>
  </g>
</svg>
