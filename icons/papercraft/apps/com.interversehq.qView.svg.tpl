<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>qView</title>
  <desc>qView's crisp outer ring, bright themed disc, layered mountain peaks, and sun dot with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="mountains"
          d="M 134 328 L 214 234 C 222 224 234 224 242 234 L 278 274 L 306 244 C 314 235 326 235 334 244 L 382 298 C 392 310 388 340 364 340 H 152 C 130 340 124 340 134 328 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.02) translate(-256 -256)">
    <!-- Outer ring disc -->
    <circle cx="256" cy="256" r="206" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <circle cx="256" cy="256" r="206" fill="{{ icon_paper }}"/>
    <circle cx="256" cy="256" r="176" fill="{{ icon_body }}"/>
    <circle cx="256" cy="256" r="168" fill="url(#main)"/>
    <!-- Sun & mountain silhouette -->
    <circle cx="320" cy="186" r="28" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.45"/>
    <circle cx="320" cy="186" r="28" fill="{{ icon_paper }}"/>
    <use href="#mountains" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.45"/>
    <use href="#mountains" fill="{{ icon_paper }}"/>
  </g>
</svg>
