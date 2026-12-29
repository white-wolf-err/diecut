<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>BoxCraft</title>
  <desc>Rounded blue squircle with a domed tortoise shell and peering head.</desc>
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
    <path d="M 196 290 C 204 196 266 146 342 152 C 378 156 398 182 400 220 L 400 326 L 228 326 Z" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.24"/>
    <path d="M 196 290 C 204 196 266 146 342 152 C 378 156 398 182 400 220 L 400 326 L 228 326 Z" fill="{{ icon_paper }}"/>
    <path d="M 262 246 L 314 216 L 364 246 L 364 294 L 262 294 Z M 228 246 L 262 246 M 314 216 L 314 166 M 364 246 L 394 232" fill="none" stroke="{{ icon_contrast }}" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/>
    <path d="M 244 304 C 218 286 196 254 166 246 C 122 234 94 256 96 294 C 98 330 132 346 176 342 L 194 374 L 244 374 Z" fill="{{ icon_paper }}" stroke="{{ icon_contrast }}" stroke-width="10" stroke-linejoin="round"/>
    <circle cx="144" cy="278" r="10" fill="{{ icon_contrast }}"/>
  </g>
</svg>
