<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>SchedExt GUI Manager</title>
  <desc>An open three-quarter cogwheel representing CPU scheduling, with hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="100" y1="412" x2="412" y2="100" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{{ icon_main }}"/>
      <stop offset="100%" stop-color="{{ icon_mark }}"/>
    </linearGradient>
    <path id="scx-gear" fill-rule="evenodd" d="M 256.0 256.0 L 378.3 218.2 L 435.6 215.8 L 440.0 259.7 L 383.4 268.8 L 369.2 315.7 L 411.4 354.6 L 383.5 388.7 L 337.0 355.1 L 293.8 378.3 L 296.2 435.6 L 252.3 440.0 L 243.2 383.4 L 196.3 369.2 L 157.4 411.4 L 123.3 383.5 L 156.9 337.0 L 133.7 293.8 L 76.4 296.2 L 72.0 252.3 L 128.6 243.2 L 142.8 196.3 L 100.6 157.4 L 128.5 123.3 L 175.0 156.9 L 218.2 133.7 L 215.8 76.4 L 259.7 72.0 L 268.8 128.6 Z M 312.0 256.0 A 56 56 0 1 0 200.0 256.0 A 56 56 0 1 0 312.0 256.0 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.06) translate(-256 -256)">
    <use href="#scx-gear" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <use href="#scx-gear" fill="url(#main)"/>
  </g>
</svg>
