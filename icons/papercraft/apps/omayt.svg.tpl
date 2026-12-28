<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Omayt</title>
  <desc>Rounded terminal window with header dots, central play button, and six-bar audio equalizer.</desc>
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
    <rect id="win" x="56" y="56" width="400" height="400" rx="68"/>
    <rect id="playbox" x="142" y="182" width="228" height="156" rx="38"/>
    <path id="tri" d="M 232 222 L 300 260 L 232 298 Z"/>
  </defs>
  <use href="#win" fill="{{ icon_shadow }}" transform="translate(0 10)" opacity="0.6"/>
  <use href="#win" fill="{{ icon_body }}" stroke="{{ icon_edge }}" stroke-width="10"/>
  <line x1="62" y1="142" x2="450" y2="142" stroke="{{ icon_edge }}" stroke-width="4"/>
  <circle cx="118" cy="100" r="14" fill="{{ icon_red }}"/>
  <circle cx="160" cy="100" r="14" fill="{{ icon_orange }}"/>
  <circle cx="202" cy="100" r="14" fill="{{ icon_main }}"/>
  <use href="#playbox" fill="{{ icon_shadow }}" transform="translate(0 8)" opacity="0.45"/>
  <use href="#playbox" fill="{{ icon_red }}"/>
  <use href="#tri" fill="{{ icon_body }}"/>
  <rect x="144" y="378" width="26" height="42" rx="7" fill="url(#main)"/>
  <rect x="183" y="356" width="26" height="64" rx="7" fill="{{ icon_mark }}"/>
  <rect x="222" y="372" width="26" height="48" rx="7" fill="{{ icon_orange }}"/>
  <rect x="261" y="350" width="26" height="70" rx="7" fill="url(#main)"/>
  <rect x="300" y="364" width="26" height="56" rx="7" fill="{{ icon_mark }}"/>
  <rect x="339" y="384" width="26" height="36" rx="7" fill="{{ icon_orange }}"/>
</svg>
