<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>mpv Media Player</title>
  <desc>mpv's iconic concentric purple disc and crisp play triangle, bare on the canvas with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_mark }}"/>
    </linearGradient>
    <path id="play" d="M 218 186 L 336 256 L 218 326 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.04) translate(-256 -256)">
    <circle cx="256" cy="256" r="210" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <circle cx="256" cy="256" r="210" fill="{{ icon_paper }}"/>
    <circle cx="256" cy="256" r="184" fill="{{ icon_body }}"/>
    <circle cx="256" cy="256" r="160" fill="url(#main)"/>
    <circle cx="242" cy="256" r="118" fill="{{ icon_paper }}" opacity="0.22"/>
    <use href="#play" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.55"/>
    <use href="#play" fill="{{ icon_paper }}"/>
  </g>
</svg>
