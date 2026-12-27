<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Kiln</title>
  <desc>A dark rounded terminal window containing a geometric kiln arch and glowing flame core, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="arch" fill-rule="evenodd"
          d="M150 368 V244 C150 182 198 136 256 136 C314 136 362 182 362 244 V368 Z
             M200 368 V256 C200 220 225 196 256 196 C287 196 312 220 312 256 V368 Z"/>
    <path id="flame"
          d="M256 232 C282 260 298 288 298 318 C298 346 280 368 256 368
             C232 368 214 346 214 318 C214 294 228 272 242 256
             C244 270 250 278 256 278 C252 262 252 246 256 232 Z"/>
    <path id="spark" d="M256 288 C270 306 276 322 276 336 C276 350 267 360 256 360 C245 360 236 350 236 336 C236 322 244 306 256 288 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.18) translate(-256 -256)">
    <rect x="84" y="84" width="344" height="344" rx="26" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <rect x="84" y="84" width="344" height="344" rx="26" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="3"/>
    <!-- Hearth base bar -->
    <rect x="132" y="366" width="248" height="22" rx="11" fill="{{ icon_shadow }}" transform="translate(0 6)"/>
    <rect x="132" y="366" width="248" height="22" rx="11" fill="{{ icon_ink }}"/>
    <!-- Kiln arch -->
    <use href="#arch" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <use href="#arch" fill="url(#main)"/>
    <!-- Inner flame -->
    <use href="#flame" fill="{{ icon_shadow }}" transform="translate(0 6)"/>
    <use href="#flame" fill="{{ icon_mark }}"/>
    <use href="#spark" fill="{{ icon_paper }}"/>
  </g>
</svg>
