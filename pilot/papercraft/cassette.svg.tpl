<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Cassette</title>
  <desc>A rounded retro tape cassette with a pale paper label, twin reels, and bottom gate, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <rect id="shell" x="48" y="106" width="416" height="300" rx="34"/>
  </defs>
  <g transform="translate(256 256) scale(1.06) translate(-256 -256)">
    <!-- Outer shell -->
    <use href="#shell" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <use href="#shell" fill="url(#main)"/>
    <!-- Label paper cutout -->
    <rect x="86" y="142" width="340" height="176" rx="18" fill="{{ icon_shadow }}" transform="translate(0 8)"/>
    <rect x="86" y="142" width="340" height="176" rx="18" fill="{{ icon_paper }}"/>
    <!-- Label stripe -->
    <rect x="86" y="166" width="340" height="30" fill="{{ icon_mark }}"/>
    <!-- Tape window -->
    <rect x="122" y="218" width="268" height="72" rx="36" fill="{{ icon_body }}"/>
    <!-- Twin reels -->
    <circle cx="176" cy="254" r="24" fill="{{ icon_paper }}"/>
    <circle cx="176" cy="254" r="11" fill="{{ icon_contrast }}"/>
    <circle cx="336" cy="254" r="24" fill="{{ icon_paper }}"/>
    <circle cx="336" cy="254" r="11" fill="{{ icon_contrast }}"/>
    <!-- Tape bar between reels -->
    <rect x="218" y="242" width="76" height="24" rx="6" fill="{{ icon_ink }}"/>
    <!-- Bottom trapezoid gate -->
    <path d="M128 406 L152 344 H360 L384 406 Z" fill="{{ icon_body }}"/>
    <circle cx="184" cy="378" r="11" fill="{{ icon_contrast }}"/>
    <circle cx="328" cy="378" r="11" fill="{{ icon_contrast }}"/>
    <rect x="226" y="370" width="60" height="16" rx="8" fill="{{ icon_edge }}"/>
  </g>
</svg>
