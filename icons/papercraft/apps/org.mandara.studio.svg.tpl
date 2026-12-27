<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Mandara Studio</title>
  <desc>Mandara Studio soaring phoenix rising above stylized ocean waves, bare on the canvas with hard shadows.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <linearGradient id="wing" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_mark }}"/>
      <stop offset="1" stop-color="{{ icon_main }}"/>
    </linearGradient>
    <path id="f_top" d="M 48 48 C 96 106 184 128 242 152 C 296 176 312 224 274 268 C 236 312 162 340 138 408 C 128 334 176 286 226 244 C 258 216 250 186 212 170 C 154 146 78 130 48 48 Z"/>
    <path id="f_mid" d="M 64 114 C 118 156 178 176 218 200 C 230 208 232 220 226 232 C 178 210 112 192 64 114 Z"/>
    <path id="f_bot" d="M 104 190 C 148 214 188 226 214 244 C 216 252 212 260 206 266 C 166 246 126 232 104 190 Z"/>
    <path id="head_top" d="M 306 142 C 330 144 352 134 374 142 C 396 150 408 168 416 188 C 398 178 380 180 364 192 C 344 206 322 218 296 222 C 304 198 312 178 314 162 C 314 152 310 146 306 142 Z"/>
    <path id="throat" d="M 294 234 C 316 224 342 204 372 194 C 350 224 320 250 284 274 C 288 258 292 246 294 234 Z"/>
    <path id="t_left" d="M 164 434 C 158 392 176 346 214 314 C 194 354 186 394 188 432 Z"/>
    <path id="t_mid" d="M 218 456 C 198 412 202 356 234 312 C 228 358 232 406 250 450 Z"/>
    <path id="t_right" d="M 278 462 C 254 426 248 374 260 324 C 282 370 320 406 390 416 C 344 436 308 454 278 462 Z"/>
    <path id="wave_in" d="M 358 272 C 396 264 426 284 428 318 C 430 356 398 386 350 386 C 324 386 302 378 286 362 C 314 366 342 358 358 340 C 374 322 372 300 358 292 C 350 288 342 292 336 298 C 338 282 346 274 358 272 Z"/>
    <path id="wave_out" d="M 366 236 C 424 234 466 276 462 334 C 458 396 404 440 322 444 C 378 424 416 384 424 334 C 430 290 406 256 366 236 Z"/>
    <path id="wave_rim" d="M 380 416 C 424 402 456 368 468 326 C 468 394 418 446 336 456 C 352 444 368 430 380 416 Z"/>
  </defs>
  <g transform="translate(256 256) scale(1.03) translate(-256 -256)">
    <g fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.58">
      <use href="#f_top"/><use href="#f_mid"/><use href="#f_bot"/>
      <use href="#head_top"/><use href="#throat"/>
      <use href="#t_left"/><use href="#t_mid"/><use href="#t_right"/>
      <use href="#wave_in"/><use href="#wave_out"/><use href="#wave_rim"/>
    </g>
    <use href="#f_bot" fill="{{ icon_paper }}"/>
    <use href="#f_mid" fill="{{ icon_main_end }}"/>
    <use href="#f_top" fill="url(#wing)"/>
    <use href="#throat" fill="{{ icon_mark }}"/>
    <use href="#head_top" fill="{{ icon_main_end }}"/>
    <ellipse cx="366" cy="159" rx="11" ry="4.5" transform="rotate(14 366 159)" fill="{{ icon_body }}"/>
    <use href="#t_left" fill="{{ icon_main_end }}"/>
    <use href="#t_mid" fill="{{ icon_mark }}"/>
    <use href="#t_right" fill="url(#main)"/>
    <use href="#wave_out" fill="{{ icon_paper }}"/>
    <use href="#wave_in" fill="{{ icon_main_end }}"/>
    <use href="#wave_rim" fill="{{ icon_main }}"/>
  </g>
</svg>
