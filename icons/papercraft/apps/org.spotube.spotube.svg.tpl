<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Spotube</title>
  <desc>Dark circular badge with crisp themed headphones silhouette and hard shadow.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <defs><circle id="disc" cx="256" cy="252" r="204"/></defs>
  <use href="#disc" fill="{{ icon_shadow }}" transform="translate(0 10)"/>
  <use href="#disc" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="5"/>
  <path d="M 136 280 A 120 120 0 0 1 376 280" fill="none" stroke="url(#main)" stroke-width="28" stroke-linecap="round"/>
  <rect x="120" y="256" width="56" height="118" rx="26" fill="{{ icon_paper }}"/>
  <rect x="336" y="256" width="56" height="118" rx="26" fill="{{ icon_paper }}"/>
  <rect x="176" y="274" width="22" height="82" rx="11" fill="{{ icon_mark }}"/>
  <rect x="314" y="274" width="22" height="82" rx="11" fill="{{ icon_mark }}"/>
</svg>
