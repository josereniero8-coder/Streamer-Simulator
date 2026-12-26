# Simulador de Streamer
Juego 2D para móvil: empiezas con una PC vieja, transmites, mejoras tu equipo y haces crecer tu canal.

La página lista está en la raíz (`index.html`, `sw.js`, `manifest.webmanifest`, iconos y fuente). El código está en `src/`:
- `data.js`: artículos, juegos y metas
- `items.js`, `art.js`, `paint.js`: dibujos, personajes y escenas
- `mini.js`: los ocho minijuegos
- `story.js`: historias con consecuencias, premios, torneos, equipo, marca, logros y primeros pasos
- `sound.js`: efectos y música
- `game.js`: reglas y pantallas

Para regenerarla después de un cambio: `sh src/build.sh && python3 src/build-app.py`

La fuente Rubik se distribuye con su propia licencia (`rubik-LICENSE.txt`).
