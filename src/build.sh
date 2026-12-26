#!/bin/sh
# Une las partes en un solo index.html
cd "$(dirname "$0")"
{ cat head.html; echo '<script>{'; echo "const \$=q=>document.querySelector(q),clamp=(v,a,b)=>Math.min(b,Math.max(a,v));"; cat sprites.js people.js screens.js shopmap.js data.js paint.js items.js art.js sound.js mini.js story.js meta.js room.js orden.js game.js; echo 'window.__g={shot,get S(){return S},get LV(){return LV},A,refresh,next,fmt,EVL,ACT,C,GAMES,GOALS,reqOk,canPlay,RG,Rig,ALT,ARTS,art,fps,item,run,MG,STO,STA,stoEv,ACH,TUT,party,gala,cup,EV,sfx,SF,audio,endLive,get people(){return S.people}};'; echo '}</script></body></html>'; } > index.html
ln -sfn ../img img
