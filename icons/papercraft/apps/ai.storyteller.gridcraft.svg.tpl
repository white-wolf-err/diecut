<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Gridcraft</title>
  <desc>True-to-original Gridcraft artwork re-tokenized to dynamic diecut palette colors with flat hard shadow.</desc>
  <defs><linearGradient id="main" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{{ icon_main }}"/><stop offset="1" stop-color="{{ icon_main_end }}"/></linearGradient>
    <clipPath id="gridcraft-tile"><rect width="512" height="512" rx="112"/></clipPath>
  </defs>
  <rect x="42.0" y="48.0" width="428.0" height="428.0" rx="93.6" fill="{{ icon_shadow }}" opacity="0.6"/>
  <g transform="translate(42.00 38.00) scale(0.83594)">
    <!-- GridCraft PLACEHOLDER icon: a ledger page with a selected cell, on GridCraft green.
       Original work; temporary until the owner's engraved creature portrait replaces it
       Palette: ink {{ icon_contrast }}, paper {{ icon_paper }},
       app colour {{ icon_main }} (proposed). -->
  
  <g clip-path="url(#gridcraft-tile)">
    <rect width="512" height="512" fill="url(#main)"/>
    <g transform="rotate(-6 256 268)" stroke="{{ icon_contrast }}" stroke-linejoin="round" stroke-linecap="round">
      <!-- page with a folded top-right corner -->
      <path d="M112 76 H336 L404 144 V440 H112 Z" fill="{{ icon_paper }}" stroke-width="14"/>
      <path d="M336 76 V144 H404" fill="none" stroke-width="12"/>
      <!-- title lines -->
      <path d="M146 106 H272 M146 130 H232" stroke-width="12"/>
      <!-- header row and row-number column, in the app colour -->
      <path d="M112 164 H404 V204 H164 V440 H112 Z" fill="{{ icon_main }}" stroke="none"/>
      <!-- grid -->
      <path d="M112 164 H404 M112 204 H404 M112 250 H404 M112 296 H404 M112 342 H404 M112 388 H404
               M164 164 V440 M244 164 V440 M324 164 V440" fill="none" stroke-width="8"/>
      <!-- the selected cell and its fill handle -->
      <rect x="244" y="250" width="80" height="46" fill="none" stroke-width="16"/>
      <rect x="312" y="284" width="24" height="24" fill="{{ icon_contrast }}" stroke="{{ icon_paper }}" stroke-width="5"/>
      <!-- double rule under the total -->
      <path d="M252 410 H316 M252 424 H316" stroke-width="7"/>
    </g>
  </g>
  </g>
</svg>
