<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>LACT</title>
  <desc>Dual-fan graphics card silhouette with bracket and themed fans.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g>
    <rect x="74" y="158" width="380" height="196" rx="26" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <path d="M 60 120 V 398" stroke="{{ icon_edge }}" stroke-width="24" stroke-linecap="round"/>
    <rect x="74" y="158" width="380" height="196" rx="26" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="10"/>
    <rect x="114" y="354" width="136" height="22" rx="6" fill="{{ icon_edge }}"/>
    <circle cx="192" cy="256" r="68" fill="{{ icon_edge }}"/>
    <circle cx="338" cy="256" r="68" fill="{{ icon_edge }}"/>
    <circle cx="192" cy="256" r="46" fill="{{ icon_body }}"/>
    <circle cx="338" cy="256" r="46" fill="{{ icon_body }}"/>
    <circle cx="192" cy="256" r="20" fill="url(#main)"/>
    <circle cx="338" cy="256" r="20" fill="{{ icon_mark }}"/>
  </g>
</svg>
