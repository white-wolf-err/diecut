<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>ArtCraft Launcher</title>
  <desc>Official geometric tilted ribbon A emblem bare on the canvas with hard flat shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <path id="mark" fill-rule="evenodd" transform="translate(46 76) scale(3.61)" d="M104.28,49.49L81.55,0h-31.23l-3.17,4.76L14.75,53.63,0,75.85l21.55,21.55,63.79-36.94,16.99,37.04,14.01-21.74-12.06-26.27ZM32.89,65.66l32.42-48.87,10.91,23.77-43.32,25.09Z"/>
  </defs>
  <use href="#mark" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
  <use href="#mark" fill="url(#main)"/>
</svg>
