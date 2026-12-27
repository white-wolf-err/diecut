<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 90 90">
  <title>btop++</title>
  <desc>btop's original stepped geometric B mark with layered retro stripes and a hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{{ icon_paper }}"/>
      <stop offset="28%" stop-color="{{ icon_main_end }}"/>
      <stop offset="62%" stop-color="{{ icon_main }}"/>
      <stop offset="100%" stop-color="{{ icon_mark }}"/>
    </linearGradient>
    <path id="b-mark" fill-rule="evenodd"
          d="M 18,4 V 84 H 60 V 68 H 67 V 52 H 60 V 36 H 67 V 20 H 60 V 4 Z
             M 35,20 H 51 V 36 H 35 Z
             M 35,52 H 51 V 68 H 35 Z"/>
  </defs>
  <g transform="translate(45 45) scale(1.02) translate(-42.5 -44)">
    <!-- Stepped back shadow plate echoing btop's layered outline -->
    <use href="#b-mark" fill="{{ icon_shadow }}" transform="translate(3 4)"/>
    <use href="#b-mark" fill="{{ icon_edge }}" transform="translate(2 2.5)"/>
    <use href="#b-mark" fill="url(#main)"/>
    <!-- Crisp horizontal scanline stripe cuts matching btop's striped B -->
    <rect x="18" y="16" width="42" height="3.2" fill="{{ icon_shadow }}" opacity="0.28"/>
    <rect x="18" y="31" width="49" height="3.2" fill="{{ icon_shadow }}" opacity="0.28"/>
    <rect x="18" y="46" width="42" height="3.2" fill="{{ icon_shadow }}" opacity="0.28"/>
    <rect x="18" y="61" width="49" height="3.2" fill="{{ icon_shadow }}" opacity="0.28"/>
  </g>
</svg>
