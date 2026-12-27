<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>COSMIC Terminal</title>
  <desc>A dark rounded terminal window with a bold chevron prompt and underscore cursor, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g transform="translate(256 256) scale(1.14) translate(-256 -256)">
    <rect x="76" y="100" width="360" height="312" rx="26" fill="{{ icon_shadow }}" transform="translate(0 9)"/>
    <rect x="76" y="100" width="360" height="312" rx="26" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="3"/>
    <!-- Prompt chevron -->
    <path d="M 152 178 L 222 228 L 152 278" fill="none" stroke="{{ icon_shadow }}" stroke-width="28" stroke-linecap="round" stroke-linejoin="round" transform="translate(0 8)"/>
    <path d="M 152 178 L 222 228 L 152 278" fill="none" stroke="url(#main)" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>
    <!-- Underscore bar -->
    <rect x="242" y="276" width="98" height="26" rx="13" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <rect x="242" y="276" width="98" height="26" rx="13" fill="{{ icon_mark }}"/>
  </g>
</svg>
