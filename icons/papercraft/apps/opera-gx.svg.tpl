<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Opera GX</title>
  <desc>Opera GX open double-ring O with inner right crescent, bare on the canvas with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_mark }}"/>
    </linearGradient>
    <path id="outer" fill-rule="evenodd" d="M 256 32.0 A 224.0 224.0 0 1 0 256 480.0 A 224.0 224.0 0 1 0 256 32.0 Z M 256 56.0 A 200.0 200.0 0 1 1 256 456.0 A 200.0 200.0 0 1 1 256 56.0 Z"/>
    <path id="loop" d="M 425.0 128.0 A 165.0 187.1 0 1 0 425.0 384.0"/>
    <path id="crescent" d="M 296.3 114.1 L 306.8 118.1 L 314.2 119.4 L 324.6 123.0 L 335.2 128.6 L 345.3 136.2 L 354.8 145.7 L 363.5 157.0 L 371.1 169.8 L 377.7 183.9 L 383.0 199.2 L 387.1 215.4 L 389.7 232.3 L 391.0 249.5 L 390.8 266.8 L 389.2 284.0 L 386.2 300.7 L 381.8 316.7 L 376.2 331.7 L 369.3 345.6 L 361.4 358.0 L 352.5 368.8 L 342.8 377.9 L 332.6 385.0 L 322.0 390.1 L 311.8 393.1 L 306.8 393.9 L 296.3 397.9 L 285.8 393.9 L 293.4 393.1 L 303.4 390.1 L 313.2 385.0 L 322.5 377.9 L 331.2 368.8 L 339.1 358.0 L 346.2 345.6 L 352.3 331.7 L 357.4 316.7 L 361.3 300.7 L 364.0 284.0 L 365.4 266.8 L 365.6 249.5 L 364.4 232.3 L 362.1 215.4 L 358.5 199.2 L 353.7 183.9 L 347.8 169.8 L 341.0 157.0 L 333.2 145.7 L 324.7 136.2 L 315.5 128.6 L 305.9 123.0 L 295.9 119.4 L 285.8 118.1 Z"/>
  </defs>
  <g>
    <use href="#loop" fill="none" stroke="{{ icon_shadow }}" stroke-width="24.0" transform="translate(0 10)" opacity="0.6"/>
    <use href="#outer" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
    <use href="#crescent" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
    <use href="#loop" fill="none" stroke="{{ icon_main_end }}" stroke-width="24.0"/>
    <use href="#outer" fill="url(#main)"/>
    <use href="#crescent" fill="{{ icon_mark }}"/>
  </g>
</svg>
