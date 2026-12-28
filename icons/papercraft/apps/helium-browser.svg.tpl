<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Helium Browser</title>
  <desc>Helium rounded squircle badge with a six-pointed diamond-tipped asterisk cutout and flat hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <rect id="tile" x="44" y="40" width="424" height="424" rx="118"/>
    <path id="star" d="M 238.0 216.0 L 227.0 120.0 L 256.0 92.0 L 285.0 120.0 L 278.2 218.4 L 355.8 160.9 L 394.6 172.0 L 384.8 211.1 L 296.2 254.4 L 384.8 292.9 L 394.6 332.0 L 355.8 343.1 L 274.0 288.0 L 285.0 384.0 L 256.0 412.0 L 227.0 384.0 L 233.8 285.6 L 156.2 343.1 L 117.4 332.0 L 127.2 292.9 L 215.8 249.6 L 127.2 211.1 L 117.4 172.0 L 156.2 160.9 Z"/>
  </defs>
  <use href="#tile" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
  <use href="#tile" fill="url(#main)"/>
  <use href="#star" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.28"/>
  <use href="#star" fill="{{ icon_paper }}"/>
</svg>
