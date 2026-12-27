<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>GNOME Boxes</title>
  <desc>Boxes' original bare 3D wireframe cube with 8 corner spheres, no background box, and hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <g id="boxes-back" stroke-linecap="round" stroke-linejoin="round">
      <rect x="172" y="172" width="168" height="168" fill="none" stroke-width="24"/>
      <line x1="88" y1="88" x2="172" y2="172" stroke-width="24"/>
      <line x1="424" y1="88" x2="340" y2="172" stroke-width="24"/>
      <line x1="88" y1="424" x2="172" y2="340" stroke-width="24"/>
      <line x1="424" y1="424" x2="340" y2="340" stroke-width="24"/>
    </g>
    <g id="boxes-front">
      <rect x="88" y="88" width="336" height="336" fill="none" stroke-width="28"/>
      <circle cx="88" cy="88" r="44"/>
      <circle cx="424" cy="88" r="44"/>
      <circle cx="88" cy="424" r="44"/>
      <circle cx="424" cy="424" r="44"/>
    </g>
    <g id="boxes-inner-nodes">
      <circle cx="172" cy="172" r="30"/>
      <circle cx="340" cy="172" r="30"/>
      <circle cx="172" cy="340" r="30"/>
      <circle cx="340" cy="340" r="30"/>
    </g>
  </defs>
  <g transform="translate(256 256) scale(0.92) translate(-256 -256)">
    <!-- Hard shadows -->
    <use href="#boxes-back" stroke="{{ icon_shadow }}" transform="translate(0 12)"/>
    <use href="#boxes-inner-nodes" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <use href="#boxes-front" stroke="{{ icon_shadow }}" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <!-- Foreground layers -->
    <use href="#boxes-back" stroke="{{ icon_main }}"/>
    <use href="#boxes-inner-nodes" fill="{{ icon_mark }}"/>
    <use href="#boxes-front" stroke="url(#main)" fill="none"/>
    <circle cx="88" cy="88" r="44" fill="{{ icon_paper }}"/>
    <circle cx="424" cy="88" r="44" fill="{{ icon_paper }}"/>
    <circle cx="88" cy="424" r="44" fill="{{ icon_paper }}"/>
    <circle cx="424" cy="424" r="44" fill="{{ icon_paper }}"/>
  </g>
</svg>
