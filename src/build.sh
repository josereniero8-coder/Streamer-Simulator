#!/bin/sh
# Une las partes en un solo index.html. Con T3=carpeta (npm i three esbuild) también rehace lib/mundo.js
cd "$(dirname "$0")"
if [ -n "$T3" ]; then mkdir -p ../lib; cp mundo.js "$T3/m.js"; (cd "$T3" && npx esbuild m.js --bundle --minify --target=safari15 --outfile=mundo.js --log-level=error) && cp "$T3/mundo.js" ../lib/mundo.js || exit 1; fi
{ sed '/<\/style><\/head>/,$d' head.html; cat horizontal.css; sed -n '/<\/style><\/head>/,$p' head.html; echo '<script src="lib/mundo.js"></script>'; echo '<script>{'; echo "const \$=q=>document.querySelector(q),clamp=(v,a,b)=>Math.min(b,Math.max(a,v));"; echo "const IMGS=[$(ls ../img | grep webp | sed 's/.*/"&"/' | paste -sd, -)];"; cat minis.js people.js data.js paint.js items.js art.js sound.js mini.js story.js meta.js room.js orden.js casa3d.js game.js; echo 'window.__g={RO,open,usar,ve,get tab(){return tab},shot,get S(){return S},get LV(){return LV},A,refresh,next,fmt,EVL,ACT,C,GAMES,GOALS,reqOk,canPlay,RG,Rig,ALT,ARTS,art,fps,item,run,MG,STO,STA,stoEv,ACH,TUT,party,gala,cup,EV,sfx,SF,audio,endLive,get people(){return S.people}};'; echo '}</script></body></html>'; } > index.html
ln -sfn ../img img; ln -sfn ../lib lib
