<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>AppFlowy</title>
  <desc>Four swirling rounded teardrop petals in themed accent colors with flat shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g>
    <g fill="{{ icon_shadow }}" transform="translate(0 10)">
      <path d="M 104 128 C 104 72 192 78 228 158 C 242 190 220 228 188 224 C 138 218 104 182 104 128 Z"/>
      <path d="M 384 104 C 440 104 434 192 354 228 C 322 242 284 220 288 188 C 294 138 330 104 384 104 Z"/>
      <path d="M 408 384 C 408 440 320 434 284 354 C 270 322 292 284 324 288 C 374 294 408 330 408 384 Z"/>
      <path d="M 128 408 C 72 408 78 320 158 284 C 190 270 228 292 224 324 C 218 374 182 408 128 408 Z"/>
    </g>
    <path d="M 104 128 C 104 72 192 78 228 158 C 242 190 220 228 188 224 C 138 218 104 182 104 128 Z" fill="{{ icon_mark }}"/>
    <path d="M 384 104 C 440 104 434 192 354 228 C 322 242 284 220 288 188 C 294 138 330 104 384 104 Z" fill="url(#main)"/>
    <path d="M 408 384 C 408 440 320 434 284 354 C 270 322 292 284 324 288 C 374 294 408 330 408 384 Z" fill="{{ icon_orange }}"/>
    <path d="M 128 408 C 72 408 78 320 158 284 C 190 270 228 292 224 324 C 218 374 182 408 128 408 Z" fill="{{ icon_paper }}"/>
  </g>
</svg>
