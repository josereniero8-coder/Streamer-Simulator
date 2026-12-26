#!/bin/sh
# Une las partes en un solo index.html
cd "$(dirname "$0")"
{ cat head.html; echo '<script>{'; echo "const \$=q=>document.querySelector(q),clamp=(v,a,b)=>Math.min(b,Math.max(a,v));"; cat data.js paint.js items.js art.js sound.js game.js; echo 'window.__g={get S(){return S},get LV(){return LV},A,refresh,next,fmt,EVL,ACT,C,GAMES,GOALS,reqOk,canPlay,RG,Rig,ALT,ARTS,ALTS,art,fps,item,run,get people(){return S.people}};'; echo '}</script></body></html>'; } > index.html
