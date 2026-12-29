<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Adobe</title>
  <desc>Rounded red squircle with the bold geometric Adobe A emblem cut in crisp paper.</desc>
  <defs>
    <rect id="tile" x="52" y="48" width="408" height="408" rx="88"/>
    <path id="left" d="M 122 130 L 222 130 L 122 372 Z"/>
    <path id="right" d="M 390 130 L 290 130 L 390 372 Z"/>
    <path id="mid" d="M 256 220 L 320 372 L 266 372 L 244 316 L 200 316 Z"/>
  </defs>
  <use href="#tile" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
  <use href="#tile" fill="{{ icon_red }}"/>
  <g fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.25">
    <use href="#left"/><use href="#right"/><use href="#mid"/>
  </g>
  <g fill="{{ icon_paper }}">
    <use href="#left"/><use href="#right"/><use href="#mid"/>
  </g>
</svg>
