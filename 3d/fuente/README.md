# Modelo 3D de la Strattos 7 Di2

Todo el modelo se genera por código, en milímetros, con el eje pedalier en el origen (x adelante, z arriba, y izquierda).

- `geo.py`: geometría oficial talla M (stack 555, reach 378, vainas 415, distancia entre ejes 995,2).
- `frame.py`: cuadro y horquilla, calcados de la foto lateral oficial, más el logo.
- `parts.py`: ruedas, transmisión, frenos, puesto de mando y sillín.
- `mats.py`, `tex.py`: materiales y texturas.
- `build.py`, `export.py`: arman la bici y la exportan.

`./generar.sh` rehace todo. El color del visor se ajusta en `pinta()` dentro de `../index.html`.
