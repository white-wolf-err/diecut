<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Alacritty</title>
  <desc>Alacritty's iconic flame A bare on the canvas without a background box, with a hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="outer-a" d="m10.065 0-8.57 21.269h3.595l6.91-16.244 6.91 16.244h3.594l-8.57-21.269z"/>
    <path id="flame" d="M12 9.935c-0.76666 1.8547-1.5334 3.7094-2.298 5.565 1.475 4.54 1.475 4.54 2.298 8.5 0.823-3.96 0.823-3.96 2.297-8.5-0.76637-1.8547-1.5315-3.7099-2.297-5.565z"/>
  </defs>
  <g transform="translate(256 256) scale(18.0) translate(-12 -12.1)">
    <use href="#outer-a" fill="{{ icon_shadow }}" transform="translate(0 0.65)"/>
    <use href="#flame" fill="{{ icon_shadow }}" transform="translate(0 0.65)"/>
    <use href="#outer-a" fill="url(#main)"/>
    <use href="#flame" fill="{{ icon_mark }}"/>
  </g>
</svg>
