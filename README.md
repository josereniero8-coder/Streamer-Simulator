# Simulador de Streamer
Juego 3D en primera persona para móvil, en horizontal: empiezas con una PC vieja, transmites, mejoras tu equipo y haces crecer tu canal.

La página lista está en la raíz (`index.html`, `sw.js`, `manifest.webmanifest`, iconos y fuente). El código está en `src/`:
- `data.js`: artículos, juegos y metas
- `items.js`, `art.js`, `paint.js`: dibujos, personajes y escenas
- `mini.js`: los trece minijuegos
- `story.js`: historias con consecuencias, premios, torneos, equipo, marca, logros y primeros pasos
- `sound.js`: efectos y música
- `game.js`, `orden.js`: reglas y pantallas
- `mundo.js`: el mundo 3D (three.js), empaquetado en `lib/mundo.js`
- `efectos.js`: reflejos, destellos, sombras de contacto, desenfoque de movimiento, partículas y la persona que se ve en el espejo. Los cuatro niveles de gráficos están en `NIV`
- `casa3d.js`: une las reglas con el mundo: caminar, sentarse, dormir, cajas
- `pc.js`, `correo.js`, `logos.js`: la PC, sus apps y sus logos
- `src/chat.js`: el chat del directo (personas, emotes, insignias, mensajes y segundo monitor). `src/casas.js`: la app Real Estate; sus maquetas salen de `src/3d/obra.py`.
- `horizontal.css`, `apps.css`: interfaz horizontal y apps de la PC

Para regenerarla después de un cambio: `sh src/build.sh && python3 src/build-app.py`. Si cambió `mundo.js`, antepone `T3=<carpeta con three y esbuild instalados>`.

La fuente Fredoka se distribuye con su propia licencia (`fredoka-LICENSE.txt`).

## Gráficos 3D

Todo se modela con Blender (`pip install bpy`) desde `src/3d/`. `glb.py` exporta cada pieza a `3d/`, y `cuartos.py` arma el cuarto. `pasillo.py` suma la cocina y el baño, y hornea la luz de toda la casa, de día y de noche (`pas-*` y `c0-*`; `python pasillo.py salida ver` saca vistas de prueba). `icons.py` y `pack.py` hacen las miniaturas de `img/`.

La persona del espejo sale de `cuerpo.py` (`cu*`). `detalles.py` hace el detalle fino que se ve al acercarse (`t-det.webp`), y `clases.py` marca en los modelos del cuarto qué es madera, tela o pintura. `hojas.py` dibuja las hojas de los árboles. La calle usa `calle-nx-*` (4096) solo en Ultra.

El logo sale de `logo.py`, y `logopack.py` genera los iconos, `img/logo.webp` y las pantallas de inicio de iPhone (`inicio/`).

## Fotos y modelos escaneados

Muebles, telas, pisos, plantas, comida, la calle de la ventana, los cielos y el auto salen de fotos y escaneos de [Poly Haven](https://polyhaven.com) (licencia CC0). `src/3d/baja.py` los descarga a la carpeta `PH`.

- `foto.py`: texturas `f-*` y pisos/paredes `t-*`; en la casa cada malla usa un material por familia (madera, lino, lana, pintura, atlas de escaneos), el tinte va en el color de vértice y la luz en su propia textura.
- `telas.py`: ropa de cama simulada (`CAMA`).
- `real.py`: materiales de foto y escaneos para los equipos y la decoración. `packu.py` cambia solo algunos retratos de la tienda.
- `hondura.py` (profundidad con Depth Anything V2, solo al preparar) y `calle_foto.py`: la calle real en 360° con paralaje, en cuatro momentos del día. `coche.py`: el auto que pasa.
- Al hornear con `pasillo.py`, día y noche tienen que salir de la misma corrida.
