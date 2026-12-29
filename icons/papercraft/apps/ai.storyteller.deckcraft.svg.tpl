<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>DeckCraft</title>
  <desc>Rounded orange squircle with a presentation screen and bar chart.</desc>
  <defs><linearGradient id="main" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{{ icon_main }}"/><stop offset="1" stop-color="{{ icon_main_end }}"/></linearGradient>
    <rect id="tile" x="48" y="44" width="416" height="416" rx="92"/>
  </defs>
  <use href="#tile" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
  <use href="#tile" fill="url(#main)"/>
  <g>
    <path d="M 256 322 V 398 M 192 398 H 320" stroke="{{ icon_contrast }}" stroke-width="18" stroke-linecap="round"/>
    <rect x="116" y="132" width="280" height="190" rx="22" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.25"/>
    <rect x="116" y="132" width="280" height="190" rx="22" fill="{{ icon_paper }}" stroke="{{ icon_contrast }}" stroke-width="14"/>
    <line x1="154" y1="176" x2="292" y2="176" stroke="{{ icon_contrast }}" stroke-width="16" stroke-linecap="round"/>
    <rect x="156" y="226" width="32" height="58" rx="4" fill="{{ icon_contrast }}"/>
    <rect x="206" y="202" width="32" height="82" rx="4" fill="{{ icon_orange }}"/>
    <rect x="256" y="236" width="32" height="48" rx="4" fill="{{ icon_contrast }}"/>
    <circle cx="338" cy="212" r="24" fill="{{ icon_contrast }}"/>
  </g>
</svg>
