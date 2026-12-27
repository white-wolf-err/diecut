<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Kestrel</title>
  <desc>A swept folded-paper bird mark in two angled wing planes with a hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="back-wing" d="M238 256 L108 118 C176 112 248 134 316 184 L288 260 Z"/>
    <path id="body" d="M56 318 C142 308 214 270 296 196 L396 122 C416 146 426 174 422 198 L458 218 L404 236 C380 308 310 366 218 386 C158 398 102 384 56 356 Z"/>
    <path id="fore-wing" d="M126 308 C184 268 238 212 288 128 C306 164 312 204 298 248 C276 314 218 352 126 364 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.12) translate(-256 -254)">
    <use href="#back-wing" fill="{{ icon_shadow }}" transform="translate(0 9)"/>
    <use href="#back-wing" fill="{{ icon_mark }}"/>
    <use href="#body" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <use href="#body" fill="url(#main)"/>
    <use href="#fore-wing" fill="{{ icon_shadow }}" transform="translate(0 9)"/>
    <use href="#fore-wing" fill="{{ icon_paper }}"/>
    <circle cx="378" cy="192" r="14" fill="{{ icon_contrast }}"/>
  </g>
</svg>
