<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>FigCraft</title>
  <desc>Rounded blue squircle with a chameleon and curled spiral tail.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <rect id="tile" x="48" y="44" width="416" height="416" rx="92"/>
  </defs>
  <use href="#tile" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
  <use href="#tile" fill="url(#main)"/>
  <g>
    <path d="M 142 222 C 136 168 184 128 248 134 C 318 140 368 196 362 276 C 358 348 306 392 238 392 C 186 392 146 362 152 316 C 156 284 186 266 218 274 C 242 280 254 302 246 322 C 238 340 218 344 206 332" fill="none" stroke="{{ icon_shadow }}" stroke-width="34" stroke-linecap="round" transform="translate(0 8)" opacity="0.22"/>
    <path d="M 140 232 C 134 166 190 124 258 134 C 324 144 374 204 366 286 L 306 286 C 306 244 282 220 248 220 L 194 250 L 140 232 Z" fill="{{ icon_paper }}"/>
    <path d="M 318 278 C 316 346 270 384 218 384 C 174 384 144 356 148 318 C 152 286 180 268 210 276 C 232 282 242 302 234 320 C 226 336 206 338 196 326" fill="none" stroke="{{ icon_paper }}" stroke-width="32" stroke-linecap="round"/>
    <circle cx="204" cy="190" r="24" fill="{{ icon_contrast }}"/>
    <circle cx="204" cy="190" r="10" fill="{{ icon_paper }}"/>
  </g>
</svg>
