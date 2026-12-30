<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Neovide</title>
  <desc>Folded Neovim N mark layered over a dark gear silhouette with flat hard shadow.</desc>
    <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{{ icon_main }}"/><stop offset="1" stop-color="{{ icon_main_end }}"/></linearGradient>
    <circle id="gear" cx="256" cy="256" r="176"/>
  </defs>
  <use href="#gear" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
  <use href="#gear" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="22" stroke-dasharray="28 20"/>
  <path d="M 148 110 L 214 66 V 446 L 148 400 Z" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
  <path d="M 364 110 L 298 66 V 446 L 364 400 Z" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
  <path d="M 148 110 L 214 66 V 446 L 148 400 Z" fill="url(#main)"/>
  <path d="M 364 110 L 298 66 V 446 L 364 400 Z" fill="{{ icon_mark }}"/>
  <path d="M 148 110 L 214 66 L 364 400 L 298 446 Z" fill="{{ icon_paper }}" opacity="0.92"/>
</svg>
