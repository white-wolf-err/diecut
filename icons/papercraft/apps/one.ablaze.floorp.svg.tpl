<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Floorp</title>
  <desc>Hexagonal Floorp browser badge with bold geometric F cutout and hard flat shadow.</desc>
    <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{{ icon_main }}"/><stop offset="1" stop-color="{{ icon_mark }}"/></linearGradient>
    <path id="hex" d="M 160 64 L 352 64 L 448 256 L 352 448 L 160 448 L 64 256 Z"/>
    <path id="fmark" d="M 172 152 L 356 152 L 356 206 L 230 206 L 230 242 L 328 242 L 328 294 L 230 294 L 230 364 L 172 364 Z"/>
  </defs>
  <use href="#hex" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
  <use href="#hex" fill="url(#main)"/>
  <use href="#fmark" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.28"/>
  <use href="#fmark" fill="{{ icon_paper }}"/>
</svg>
