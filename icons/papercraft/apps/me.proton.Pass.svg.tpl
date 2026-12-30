<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Proton Pass</title>
  <desc>Layered rounded diamond Proton Pass emblem with flat hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g>
    <rect x="128" y="128" width="256" height="256" rx="52" transform="translate(0 10) rotate(45 256 256)" fill="{{ icon_shadow }}"/>
    <rect x="128" y="128" width="256" height="256" rx="52" transform="rotate(45 256 256)" fill="{{ icon_mark }}"/>
    <rect x="164" y="164" width="196" height="196" rx="42" transform="translate(-14 14) rotate(45 262 262)" fill="url(#main)"/>
    <rect x="184" y="184" width="136" height="136" rx="30" transform="translate(0 10) rotate(45 252 252)" fill="{{ icon_paper }}" opacity="0.9"/>
  </g>
</svg>
