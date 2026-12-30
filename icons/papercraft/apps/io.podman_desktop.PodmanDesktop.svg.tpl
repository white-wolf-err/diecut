<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Podman Desktop</title>
  <desc>Dark hexagon badge with container box emblem and layered highlight rim.</desc>
    <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{{ icon_main }}"/><stop offset="1" stop-color="{{ icon_mark }}"/></linearGradient>
    <path id="hex" d="M 256 46 L 434 150 L 434 362 L 256 466 L 78 362 L 78 150 Z"/>
  </defs>
  <use href="#hex" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
  <use href="#hex" fill="{{ icon_body }}" stroke="url(#main)" stroke-width="26" stroke-linejoin="round"/>
  <rect x="148" y="192" width="216" height="128" rx="18" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
  <rect x="148" y="192" width="216" height="128" rx="18" fill="{{ icon_paper }}"/>
  <path d="M 188 220 V 292 M 222 220 V 292 M 256 220 V 292 M 290 220 V 292 M 324 220 V 292" stroke="{{ icon_body }}" stroke-width="14" stroke-linecap="round"/>
</svg>
