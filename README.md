# Simulador de Streamer
Juego 3D en primera persona para móvil, en horizontal: empiezas con una PC vieja, transmites, mejoras tu equipo y haces crecer tu canal.

La página lista está en la raíz (`index.html`, `sw.js`, `manifest.webmanifest`, iconos y fuente). El código está en `src/`:
- `data.js`: artículos, juegos y metas
- `items.js`, `art.js`, `paint.js`: dibujos, personajes y escenas
- `mini.js`: los trece minijuegos
- `story.js`: historias con consecuencias, premios, equipo, marca, logros y primeros pasos
- `habitos.js`: la vida fuera de los juegos: horario y costumbre del público, comida, siesta y gente fiel del chat
- `sound.js`: efectos y música
- `game.js`, `orden.js`: reglas y pantallas
- `mundo.js`: el mundo 3D (three.js), empaquetado en `lib/mundo.js`
- `abre.js`: la heladera y las cortinas, que se abren y se cierran
- `efectos.js`: reflejos, destellos, sombras de contacto, desenfoque de movimiento, partículas y la persona que se ve en el espejo. Los cuatro niveles de gráficos están en `NIV`
- `dibujo.js`: el estilo de dibujo animado (se elige en Ajustes; el juego empieza en realista). Tuerce la casa en el sombreador (`tuerce`), exagera muebles y equipo (`MUE`, `EQU`), repinta las fotos con un filtro de pincel al cargarlas (`repinta`) y dibuja sus propios pisos, azulejos, maderas y empapelados. Con el estilo realista no corre nada de esto
- `webcam.js`: la persona en 3D que se ve en la cámara del directo, sentada, con los brazos en el teclado y el mouse. El cuarto queda guardado como fondo y solo ella se dibuja en cada cuadro
- `manos.js`: los brazos en primera persona: manos libres, agarrar objetos, llevar muebles por los bordes y la llave al llegar. Usa los mismos brazos que `webcam.js`
- `casa3d.js`: une las reglas con el mundo: caminar, sentarse, dormir, cajas
- `pc.js`, `correo.js`, `logos.js`: la PC, sus apps y sus logos
- `src/chat.js`: el chat del directo (personas, emotes, insignias, mensajes, modo lento, solo suscriptores y segundo monitor). `src/casas.js`: la app Real Estate; sus maquetas salen de `src/3d/obra.py`.
- `horizontal.css`, `apps.css`: interfaz horizontal y apps de la PC

Para regenerarla después de un cambio: `T3=<carpeta con three, esbuild y acorn instalados> sh src/build.sh && python3 src/build-app.py`.

Idiomas: `src/idiomas.txt` tiene un texto por línea (español|inglés|portugués|francés). Al compilar se generan los archivos de `lang/`.

La fuente Fredoka se distribuye con su propia licencia (`fredoka-LICENSE.txt`). La letra a mano de la carta y las cajas es Caveat (`caveat-LICENSE.txt`, SIL OFL).

## Gráficos 3D

Todo se modela con Blender (`pip install bpy`) desde `src/3d/`. `glb.py` exporta cada pieza a `3d/`, y `cuartos.py` arma el cuarto. `pasillo.py` suma la cocina y el baño, y hornea la luz de toda la casa, de día y de noche (`pas-*` y `c0-*`; `python pasillo.py salida ver` saca vistas de prueba). `icons.py` y `pack.py` hacen las miniaturas de `img/`. `nevera.py` arma el interior de la heladera (`nev*`) con los objetos escaneados de la cocina, que saca `saca.mjs` de `pas.glb`.

`src/3d/pulgar.mjs` cierra el hueco del pulgar en `3d/cu.glb`. Si se vuelve a exportar el cuerpo con `cuerpo.py`, hay que correrlo otra vez con `u,v` = `0.63004,0.37656`.

La persona del espejo sale de `cuerpo.py` (`cu*`). `detalles.py` hace el detalle fino que se ve al acercarse (`t-det.webp`), y `clases.py` marca en los modelos del cuarto qué es madera, tela o pintura.

El logo sale de `logo.py`, y `logopack.py` genera los iconos, `img/logo.webp` y las pantallas de inicio de iPhone (`inicio/`).

## La calle y el clima

La calle de la ventana es un lugar en 3D a escala real, en el mismo mundo que el departamento (la vereda está 6,46 m más abajo), pensado para poder salir más adelante. Todavía falta la fachada de nuestro edificio: por ahora solo aparece en los reflejos.

1. `src/3d/arboles.mjs` genera los árboles con [ez-tree](https://github.com/dgreenheck/ez-tree) (MIT, `ez-tree-LICENSE.txt`).
2. `src/3d/calle.py salida ver` saca vistas de prueba y `calle.py salida hornea` calcula la luz por partes: cielo, sol de mañana, de tarde y de atardecer, y faroles.
3. `src/3d/calle_arma.py salida` escribe `calle.glb` (después pasa por `opt.mjs`), las texturas `calle-*`, los cielos `cielo-*` y `calle.json`.

`src/calle.js` la dibuja: mezcla las luces según la hora y el clima, y hace los reflejos, la lluvia, los charcos, las gotas del vidrio y los relámpagos. Para que corra en cualquier teléfono, la calle se dibuja una sola vez por hora y clima (`retrata`) y la ventana muestra esa imagen, corregida según dónde estés parado; la lluvia y las gotas siguen vivas. Con `entera=1` se dibuja completa en cada cuadro, que es lo que hará falta para caminar por ella. El clima (despejado, nublado, lluvia o tormenta) sale del día del juego con `climaDe`, así que es siempre el mismo para la misma partida.

Las fachadas, faroles, texturas y cielos son de [Poly Haven](https://polyhaven.com) (CC0). Los autos están modelados en `calle.py`.

## Fotos y modelos escaneados

Muebles, telas, pisos, plantas y comida salen de fotos y escaneos de [Poly Haven](https://polyhaven.com) (licencia CC0). `src/3d/baja.py` los descarga a la carpeta `PH`. Las paltas de la heladera son el modelo Avocado de [glTF-Sample-Assets](https://github.com/KhronosGroup/glTF-Sample-Assets) (Microsoft, CC0).

- `foto.py`: texturas `f-*` y pisos/paredes `t-*`; en la casa cada malla usa un material por familia (madera, lino, lana, pintura, atlas de escaneos), el tinte va en el color de vértice y la luz en su propia textura.
- `telas.py`: ropa de cama simulada (`CAMA`).
- `real.py`: materiales de foto y escaneos para los equipos y la decoración. `packu.py` cambia solo algunos retratos de la tienda.
- Al hornear con `pasillo.py`, día y noche tienen que salir de la misma corrida.

Los equipos (gabinetes, teclados, mouse, audífonos, micrófonos, cámaras y sillas) están en `src/3d/m3.py`, con relieves finos que `glb.py` hornea como mapa de normales. El micrófono de radio, la silla negra, las luces de pie y los paneles acústicos están en `src/3d/nuevos.py`. La ropa, la piel y los ojos de los personajes (`src/3d/ropa.py`, `src/3d/iris.py`) parten de los paquetes de [MakeHuman](https://static.makehumancommunity.org) con licencia CC0.

Las placas de seguidores (`3d/plq1..4.glb`: bronce, plata, oro y diamante) salen de `src/3d/placas.py`, que también hace sus retratos para la celebración (`img/plq*.webp`). El nombre del canal lo escribe el juego sobre la chapa (`premios` en `mundo.js`).

Lo que va sobre la estantería y la mesita (`src/3d/repi.py`, modelos `3d/repi*.glb`) se hornea aparte con `glb.py`. Si se vuelve a hornear el cuarto, hay que pasar `src/3d/quita.mjs` a `c0.glb` para sacar las copias simplificadas.

## Sonidos

`src/sonidos.py` corta las grabaciones y las junta en `3d/son.bin`; `src/sound.js` las reproduce y mezcla el ambiente según dónde estés. Son grabaciones CC0 de [Freesound](https://freesound.org), tomadas del conjunto FSD50K:

| Para qué | Id | Autor |
|---|---|---|
| Pisadas en madera y en baldosa | 366111, 371015 | dkiller2204, theshuggie |
| Teclado y mouse | 423648, 333575 | greenvwbeetle, Sillyslimeball |
| Interruptor y botón de la PC | 249931, 414763 | hintringer, michorvath |
| Ventiladores de la PC | 269744 | Sevin7 |
| Puerta y llaves | 237403, 266441 | squareal, contramundum |
| Cajón, silla y caja de cartón | 364106, 151892, 334214 | Rudmer_Rotteveel, carroll27, Sethroph |
| Caja registradora | 209578 | Zott820 |
| Público y aplausos | 397434, 138111 | FoolBoyMedia, snakebarney |
| Pájaros, ciudad y grillos | 207120, 394913, 202749 | ahill86, nikviolinist97, rayjensen |
| Heladera y reloj | 413566, 256544 | p0lter, Kodack |

`src/sonidos_clima.py` agrega la lluvia ([Rain on Window Loop](https://opengameart.org/content/rain-on-window-loop)) y el trueno ([Rain + Long Thunder](https://opengameart.org/content/rain-long-thunder)), los dos CC0 de OpenGameArt.

## App de Android

`android/` es la app para Play Store: muestra el mismo juego, con todos los archivos adentro y sin internet. Después de compilar el juego: `python3 android/prepara.py` y, en `android/`, `gradle -Pfirma=<firma.properties> :app:bundleRelease`. La clave de firma no está en el repositorio.
