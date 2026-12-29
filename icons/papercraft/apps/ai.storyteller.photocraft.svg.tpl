<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>PhotoCraft</title>
  <desc>Rounded blue squircle with a stylized kitsune fox and fanned tails.</desc>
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
    <path d="M 278 336 C 330 332 396 294 404 218 C 364 236 336 264 318 292 C 350 236 364 174 332 132 C 304 168 286 218 278 262 C 282 222 274 178 242 150 C 234 198 240 248 252 288 Z" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.24"/>
    <path d="M 278 336 C 330 332 396 294 404 218 C 364 236 336 264 318 292 C 350 236 364 174 332 132 C 304 168 286 218 278 262 C 282 222 274 178 242 150 C 234 198 240 248 252 288 Z" fill="{{ icon_paper }}"/>
    <path d="M 140 162 L 170 218 L 204 198 L 216 140 L 236 218 C 254 242 256 276 238 308 C 266 322 282 356 274 398 L 154 398 C 146 346 156 308 168 292 L 116 260 L 146 232 Z" fill="{{ icon_paper }}" stroke="{{ icon_contrast }}" stroke-width="10" stroke-linejoin="round"/>
    <circle cx="176" cy="242" r="9" fill="{{ icon_contrast }}"/>
    <circle cx="118" cy="258" r="10" fill="{{ icon_contrast }}"/>
    <path d="M 164 398 L 176 346 M 212 398 L 220 352" stroke="{{ icon_contrast }}" stroke-width="9" stroke-linecap="round"/>
  </g>
</svg>
