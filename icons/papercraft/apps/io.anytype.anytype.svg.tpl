<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Anytype</title>
  <desc>Dark rounded squircle with Anytype bar, circle, and vertical pillar trio.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <defs><rect id="t" x="52" y="48" width="408" height="408" rx="92"/></defs>
  <use href="#t" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
  <use href="#t" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="5"/>
  <g fill="{{ icon_shadow }}" transform="translate(0 8)">
    <rect x="174" y="122" width="152" height="58" rx="14"/>
    <circle cx="204" cy="296" r="76"/>
    <rect x="302" y="208" width="60" height="172" rx="14"/>
  </g>
  <rect x="174" y="122" width="152" height="58" rx="14" fill="{{ icon_paper }}"/>
  <circle cx="204" cy="296" r="76" fill="url(#main)"/>
  <rect x="302" y="208" width="60" height="172" rx="14" fill="{{ icon_paper }}"/>
</svg>
