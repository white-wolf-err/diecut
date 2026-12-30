<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>OrcaSlicer</title>
  <desc>Paper rounded squircle with stylized diving orca silhouette and diagonal accent cut.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <defs>
    <rect id="tile" x="48" y="44" width="416" height="416" rx="92"/>
  </defs>
  <use href="#tile" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
  <use href="#tile" fill="{{ icon_paper }}"/>
  <path d="M 192 92 C 254 88 334 114 358 176 C 378 228 340 282 276 318 L 154 404 C 194 344 218 286 196 248 L 136 226 C 148 196 184 184 216 184 L 222 142 C 198 134 176 118 192 92 Z" fill="{{ icon_contrast }}"/>
  <path d="M 164 388 L 352 214 L 312 310 L 210 388 Z" fill="url(#main)"/>
  <ellipse cx="268" cy="144" rx="22" ry="12" transform="rotate(-14 268 144)" fill="{{ icon_paper }}"/>
</svg>
