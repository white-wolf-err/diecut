<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>System Utilities (uuctl)</title>
  <desc>A bright crisp 8-tooth gear cogwheel with a pale inner ring and hollow center, with hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="sys-gear" fill-rule="evenodd" d="M 405.21 285.00 L 454.51 311.05 L 437.72 353.03 L 384.05 337.89 L 341.00 382.01 L 357.44 435.29 L 315.88 453.10 L 288.64 404.45 L 227.00 405.21 L 200.95 454.51 L 158.97 437.72 L 174.11 384.05 L 129.99 341.00 L 76.71 357.44 L 58.90 315.88 L 107.55 288.64 L 106.79 227.00 L 57.49 200.95 L 74.28 158.97 L 127.95 174.11 L 171.00 129.99 L 154.56 76.71 L 196.12 58.90 L 223.36 107.55 L 285.00 106.79 L 311.05 57.49 L 353.03 74.28 L 337.89 127.95 L 382.01 171.00 L 435.29 154.56 L 453.10 196.12 L 404.45 223.36 Z M 348.00 256.00 A 92.00 92.00 0 1 0 164.00 256.00 A 92.00 92.00 0 1 0 348.00 256.00 Z"/>
    <path id="sys-ring" fill-rule="evenodd" d="M 256 154 A 102 102 0 1 0 256 358 A 102 102 0 1 0 256 154 Z M 256 184 A 72 72 0 1 1 256 328 A 72 72 0 1 1 256 184 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.0) translate(-256 -256)">
    <use href="#sys-gear" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <use href="#sys-gear" fill="url(#main)"/>
    <use href="#sys-ring" fill="{{ icon_paper }}"/>
  </g>
</svg>
