<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>SoundCraft</title>
  <desc>Rounded blue squircle with a singing bird and sound wave arcs.</desc>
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
    <path d="M 186 210 L 122 218 L 176 244 L 136 274 L 194 268 C 204 330 248 394 330 398 L 396 398 L 396 266 C 394 188 338 144 266 154 C 222 160 194 180 186 210 Z" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.24"/>
    <path d="M 186 210 L 122 218 L 176 244 L 136 274 L 194 268 C 204 330 248 394 330 398 L 396 398 L 396 266 C 394 188 338 144 266 154 C 222 160 194 180 186 210 Z" fill="{{ icon_paper }}"/>
    <path d="M 186 210 L 122 218 L 176 244 L 136 274 L 194 268 Z" fill="{{ icon_contrast }}"/>
    <circle cx="238" cy="220" r="24" fill="{{ icon_contrast }}"/>
    <circle cx="238" cy="220" r="10" fill="{{ icon_paper }}"/>
    <path d="M 278 300 C 316 292 356 306 384 336 M 288 336 C 322 330 356 342 380 366" fill="none" stroke="{{ icon_contrast }}" stroke-width="11" stroke-linecap="round"/>
    <path d="M 110 190 A 38 38 0 0 0 108 264 M 84 166 A 68 68 0 0 0 82 288" fill="none" stroke="{{ icon_paper }}" stroke-width="10" stroke-linecap="round"/>
  </g>
</svg>
