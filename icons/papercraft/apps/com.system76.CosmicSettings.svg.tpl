<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>COSMIC Settings</title>
  <desc>A rounded tile containing a pale ring and a pill toggle switch, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <rect id="tile" x="56" y="56" width="400" height="400" rx="68"/>
  </defs>
  <g transform="translate(256 256) scale(1.04) translate(-256 -256)">
    <use href="#tile" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <use href="#tile" fill="url(#main)"/>
    <circle cx="256" cy="256" r="142" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.45"/>
    <circle cx="256" cy="256" r="142" fill="{{ icon_mark }}"/>
    <circle cx="256" cy="256" r="118" fill="{{ icon_paper }}"/>
    <!-- Pill toggle switch -->
    <rect x="160" y="202" width="192" height="108" rx="54" fill="{{ icon_body }}"/>
    <circle cx="298" cy="256" r="40" fill="{{ icon_paper }}"/>
  </g>
</svg>
