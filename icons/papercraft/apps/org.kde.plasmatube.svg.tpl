<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>PlasmaTube</title>
  <desc>Dark rounded tile with angled filmstrip play chevron and hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <defs><rect id="tile" x="52" y="48" width="408" height="408" rx="84"/></defs>
  <use href="#tile" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
  <use href="#tile" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="5"/>
  <path d="M 140 132 L 386 232 L 386 280 L 140 380 L 140 318 L 288 256 L 140 194 Z" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
  <path d="M 140 132 L 386 232 L 386 280 L 288 256 L 140 194 Z" fill="url(#main)"/>
  <path d="M 140 318 L 288 256 L 386 280 L 140 380 Z" fill="{{ icon_mark }}"/>
  <path d="M 164 166 H 184 M 216 188 H 236 M 268 210 H 288 M 164 342 H 184 M 216 320 H 236 M 268 298 H 288" stroke="{{ icon_paper }}" stroke-width="14" stroke-linecap="round"/>
</svg>
