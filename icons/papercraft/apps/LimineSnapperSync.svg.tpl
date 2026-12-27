<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Limine Snapper Sync</title>
  <desc>LimineSnapperSync's circuit-trace camera ring emblem, bare on the canvas with a hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_mark }}"/>
    </linearGradient>
    <g id="limine-mark" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <!-- Outer open camera-like frame -->
      <path d="M 328 148 H 244 L 222 112 H 146 L 124 148 H 76 A 26 26 0 0 0 50 174 V 338 A 26 26 0 0 0 76 364 H 326 L 352 332" stroke-width="26"/>
      <!-- Center lens circle -->
      <circle cx="192" cy="256" r="66" stroke-width="26"/>
      <!-- 3 circuit traces to nodes -->
      <path d="M 328 148 H 416" stroke-width="22"/>
      <path d="M 278 242 H 434" stroke-width="22"/>
      <path d="M 252 304 H 386 L 414 338 H 440" stroke-width="22"/>
      <circle cx="434" cy="148" r="20" stroke-width="18"/>
      <circle cx="452" cy="242" r="20" stroke-width="18"/>
      <circle cx="454" cy="338" r="20" stroke-width="18"/>
    </g>
  </defs>
  <g transform="translate(256 256) scale(0.96) translate(-256 -256)">
    <use href="#limine-mark" stroke="{{ icon_shadow }}" transform="translate(0 12)"/>
    <use href="#limine-mark" stroke="url(#main)"/>
  </g>
</svg>
