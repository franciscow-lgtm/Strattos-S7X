#!/bin/sh
# Regenera los modelos (.glb), cadena.json, espuma.json y sombra.png. La primera vez tarda unos 8 minutos.
# Requiere Python 3.13 y Node.
set -e
cd "$(dirname "$0")"
python3 -m venv salida/v && salida/v/bin/pip -q install bpy==5.3.1 numpy pillow scipy scikit-image fonttools brotli
npm i --no-save --prefix . @gltf-transform/cli@4.5.1 @fontsource/montserrat
PY=salida/v/bin/python
$PY tex.py && $PY build.py && $PY export.py && $PY sombra.py && $PY atril.py
sh empaca.sh
