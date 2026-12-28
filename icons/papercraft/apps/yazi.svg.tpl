<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Yazi</title>
  <desc>Bare side-profile duck silhouette with beak, wing, feet, and eye, styled with flat layered paper shapes and hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="feet" d="M 180 398 C 176 440 198 460 236 458 C 258 456 270 444 276 432 C 282 446 298 458 326 458 C 364 458 380 436 376 396 Z"/>
    <path id="body" d="M 206 232 C 154 252 126 298 134 352 C 142 406 196 426 286 426 C 378 426 426 382 436 308 C 440 272 444 238 430 234 C 414 230 398 258 384 268 C 350 248 310 236 272 232 Z"/>
    <path id="head" d="M 250 56 C 192 56 154 98 154 150 C 154 186 174 214 202 228 L 202 246 C 228 252 256 250 280 240 L 280 228 C 318 214 342 184 342 146 C 342 94 304 56 250 56 Z"/>
    <path id="beak" d="M 164 134 L 74 162 C 66 165 66 174 74 178 C 96 190 132 198 166 194 C 178 192 186 184 184 172 C 182 156 176 142 164 134 Z"/>
    <path id="wing" d="M 380 198 C 366 198 358 228 338 252 C 316 276 266 284 258 320 C 252 352 282 372 324 370 C 372 368 408 330 410 278 C 412 240 398 198 380 198 Z"/>
  </defs>
  <use href="#feet" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.5"/>
  <use href="#body" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.5"/>
  <use href="#head" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.45"/>
  <use href="#beak" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.5"/>
  <use href="#feet" fill="{{ icon_orange }}"/>
  <use href="#body" fill="{{ icon_paper }}"/>
  <use href="#wing" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.22"/>
  <use href="#wing" fill="url(#main)"/>
  <use href="#head" fill="url(#main)"/>
  <use href="#beak" fill="{{ icon_orange }}"/>
  <circle cx="222" cy="144" r="19" fill="{{ icon_contrast }}"/>
  <circle cx="216" cy="138" r="5" fill="{{ icon_paper }}"/>
</svg>
