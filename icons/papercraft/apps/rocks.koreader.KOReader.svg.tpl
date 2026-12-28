<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>KOReader</title>
  <desc>Rounded e-reader book cover with right page edge, notched bookmark ribbon, K chevron, and bottom O arch.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <rect id="pages" x="108" y="42" width="320" height="420" rx="68"/>
    <rect id="cover" x="82" y="42" width="324" height="420" rx="68"/>
    <path id="ribbon" d="M 134 42 L 194 42 L 194 274 L 164 246 L 134 274 Z"/>
    <path id="karm" d="M 304 42 L 368 42 L 266 154 L 386 274 L 316 274 L 222 178 C 208 164 208 144 222 130 Z"/>
    <path id="oarch" d="M 118 462 A 126 126 0 0 1 370 462 L 316 462 A 72 72 0 0 0 172 462 Z"/>
  </defs>
  <use href="#pages" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.55"/>
  <use href="#pages" fill="{{ icon_paper }}"/>
  <use href="#cover" fill="url(#main)"/>
  <use href="#ribbon" fill="{{ icon_paper }}"/>
  <use href="#karm" fill="{{ icon_paper }}"/>
  <use href="#oarch" fill="{{ icon_paper }}"/>
</svg>
