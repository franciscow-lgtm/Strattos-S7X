# Modelo 3D de la Strattos 7 Di2

Todo el modelo se genera por código, en milímetros, con el eje pedalier en el origen (x adelante, z arriba, y izquierda).

- `geo.py`: geometría talla S (stack 544,3, reach 369, vainas 415, distancia entre ejes 989,3). También guarda la M; se cambia con `TALLA`.
- `frame.py`: cuadro y horquilla, calcados de la foto lateral oficial y llevados a la talla S, más el logo.
- `cambio.py`: cambio trasero RD-R7150 y desviador FD-R7150, medidos sobre las fotos de producto de Shimano.
- `parts.py`: ruedas, resto de la transmisión, frenos, puesto de mando, sillín y piezas internas.
- `kit.py`: fusible UDH, cuña de la tija y abrazadera del desviador, según los planos del manual de la Strattos.
- `atril.py`: atril HardPro H04 y las cosas del lavado (balde, cepillos, lubricante, paños, espuma).
- `mats.py`, `tex.py`: materiales y texturas.
- `piezas.py`: a qué pieza del despiece pertenece cada objeto.
- `build.py`, `export.py`, `sombra.py`, `empaca.sh`: arman, exportan y comprimen.

`./generar.sh` rehace todo.

En la carpeta de arriba, `despiece.js` tiene los nombres, el movimiento y los capítulos de "Desarmar", y `limpieza.js` los pasos de "Limpieza". `fichas.js` tiene los datos, aprietes y fuentes que se ven al tocar cada pieza. Se editan sin volver a generar el modelo. El color de la pintura se ajusta en `prepara()` dentro de `index.html`.
