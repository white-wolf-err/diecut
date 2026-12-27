<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Qt5 Settings</title>
  <desc>Desktop theme window with left dock icons and a crisp Qt5 badge, with hard flat shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <rect id="win" x="56" y="84" width="368" height="316" rx="26"/>
    <circle id="badge" cx="388" cy="364" r="96"/>
  </defs>
  <g>
    <use href="#win" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
    <use href="#win" fill="url(#main)"/>
    <path d="M 56 358 H 424 V 374 C 424 388 412 400 398 400 H 82 C 68 400 56 388 56 374 Z" fill="{{ icon_body }}"/>
    <g fill="{{ icon_paper }}">
      <rect x="78" y="110" width="40" height="40" rx="8"/>
      <rect x="78" y="166" width="40" height="40" rx="8"/>
      <rect x="78" y="222" width="40" height="40" rx="8"/>
      <rect x="78" y="278" width="40" height="40" rx="8"/>
    </g>
    <rect x="168" y="182" width="170" height="114" rx="14" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.45"/>
    <rect x="168" y="182" width="170" height="114" rx="14" fill="{{ icon_paper }}"/>
    <path d="M 168 196 C 168 188 174 182 182 182 H 324 C 332 182 338 188 338 196 V 214 H 168 Z" fill="{{ icon_body }}"/>
    <use href="#badge" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
    <use href="#badge" fill="{{ icon_paper }}"/>
    <path d="M 352 310 H 426 V 332 H 374 V 352 H 400 C 420 352 432 366 432 385 C 432 406 416 420 390 420 C 368 420 352 409 346 392 L 368 384 C 372 394 379 398 390 398 C 402 398 409 393 409 384 C 409 375 402 370 390 370 H 352 Z" fill="{{ icon_body }}" transform="translate(0 6)" opacity="0.25"/>
    <path d="M 352 310 H 426 V 332 H 374 V 352 H 400 C 420 352 432 366 432 385 C 432 406 416 420 390 420 C 368 420 352 409 346 392 L 368 384 C 372 394 379 398 390 398 C 402 398 409 393 409 384 C 409 375 402 370 390 370 H 352 Z" fill="{{ icon_contrast }}"/>
  </g>
</svg>
