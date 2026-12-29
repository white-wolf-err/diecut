<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>CADCraft</title>
  <desc>Blueprint grid squircle with a drafting set-square triangle and arc.</desc>
  <defs><linearGradient id="main" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{{ icon_main }}"/><stop offset="1" stop-color="{{ icon_main_end }}"/></linearGradient>
    <rect id="tile" x="48" y="44" width="416" height="416" rx="92"/>
  </defs>
  <use href="#tile" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
  <use href="#tile" fill="url(#main)"/>
  <g>
    <path d="M 128 44 V 460 M 208 44 V 460 M 288 44 V 460 M 368 44 V 460 M 48 124 H 464 M 48 204 H 464 M 48 284 H 464 M 48 364 H 464" stroke="{{ icon_contrast }}" stroke-width="3" opacity="0.22"/>
    <path fill-rule="evenodd" d="M 122 146 L 364 388 L 122 388 Z M 166 252 L 166 344 L 258 344 Z" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.25"/>
    <path fill-rule="evenodd" d="M 122 146 L 364 388 L 122 388 Z M 166 252 L 166 344 L 258 344 Z" fill="{{ icon_paper }}" stroke="{{ icon_contrast }}" stroke-width="14" stroke-linejoin="round"/>
    <path d="M 278 164 A 118 118 0 0 1 394 278" fill="none" stroke="{{ icon_contrast }}" stroke-width="12" stroke-linecap="round"/>
    <circle cx="282" cy="274" r="14" fill="{{ icon_contrast }}"/>
    <circle cx="394" cy="278" r="16" fill="{{ icon_orange }}"/>
  </g>
</svg>
