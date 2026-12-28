<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>iLoader</title>
  <desc>Bold framed L block with a recessed dark interior and floating download arrow in the upper-right quadrant.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="frame" d="M 64 56 L 238 56 L 238 274 L 448 274 L 448 456 L 64 456 Z"/>
    <path id="inner" d="M 100 92 L 202 92 L 202 310 L 412 310 L 412 420 L 100 420 Z"/>
    <path id="arrow" d="M 332 76 L 364 76 L 364 152 L 402 114 L 424 136 L 348 212 L 272 136 L 294 114 L 332 152 Z"/>
    <rect id="tray" x="268" y="218" width="160" height="28" rx="4"/>
  </defs>
  <use href="#frame" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
  <use href="#frame" fill="url(#main)"/>
  <use href="#inner" fill="{{ icon_body }}"/>
  <use href="#arrow" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.45"/>
  <use href="#tray" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.45"/>
  <use href="#arrow" fill="{{ icon_mark }}"/>
  <use href="#tray" fill="{{ icon_mark }}"/>
</svg>
