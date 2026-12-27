<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Tweaks for COSMIC</title>
  <desc>A circular pale badge with a magic wand, sparkles, and an overlapping gear emblem, with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <g transform="translate(256 256) scale(1.02) translate(-256 -256)">
    <circle cx="242" cy="242" r="180" fill="{{ icon_shadow }}" transform="translate(0 12)"/>
    <circle cx="242" cy="242" r="180" fill="{{ icon_edge }}"/>
    <circle cx="242" cy="242" r="154" fill="{{ icon_paper }}"/>
    <!-- Diagonal magic wand -->
    <g transform="translate(236 242) rotate(-45)">
      <rect x="-18" y="-102" width="36" height="204" rx="14" fill="{{ icon_body }}"/>
      <rect x="-18" y="-102" width="36" height="52" rx="12" fill="url(#main)"/>
    </g>
    <!-- 4-point sparkles -->
    <path d="M 162 126 L 170 150 L 194 158 L 170 166 L 162 190 L 154 166 L 130 158 L 154 150 Z" fill="url(#main)"/>
    <path d="M 218 112 L 223 128 L 239 133 L 223 138 L 218 154 L 213 138 L 197 133 L 213 128 Z" fill="{{ icon_mark }}"/>
    <!-- Overlapping gear badge -->
    <circle cx="372" cy="372" r="92" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
    <circle cx="372" cy="372" r="92" fill="{{ icon_body }}"/>
    <path fill-rule="evenodd" fill="{{ icon_mark }}" d="M 428.00 372.00 L 445.85 376.65 L 442.01 395.97 L 423.74 393.43 L 411.60 411.60 L 420.94 427.51 L 404.56 438.45 L 393.43 423.74 L 372.00 428.00 L 367.35 445.85 L 348.03 442.01 L 350.57 423.74 L 332.40 411.60 L 316.49 420.94 L 305.55 404.56 L 320.26 393.43 L 316.00 372.00 L 298.15 367.35 L 301.99 348.03 L 320.26 350.57 L 332.40 332.40 L 323.06 316.49 L 339.44 305.55 L 350.57 320.26 L 372.00 316.00 L 376.65 298.15 L 395.97 301.99 L 393.43 320.26 L 411.60 332.40 L 427.51 323.06 L 438.45 339.44 L 423.74 350.57 Z M 400.00 372.00 A 28.00 28.00 0 1 0 344.00 372.00 A 28.00 28.00 0 1 0 400.00 372.00 Z"/>
  </g>
</svg>
