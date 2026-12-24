#!/bin/sh
# Regenera ../strattos.glb, ../strattos-7-di2.glb y ../cadena.json (unos 5 minutos).
# Requiere Python 3.13 y Node.
set -e
cd "$(dirname "$0")"
python3 -m venv salida/v && salida/v/bin/pip -q install bpy==5.3.1 numpy pillow scipy scikit-image fonttools brotli
npm i --no-save --prefix . @gltf-transform/cli@4.5.1 @fontsource/montserrat
PY=salida/v/bin/python
$PY tex.py && $PY build.py && $PY export.py
G=node_modules/.bin/gltf-transform
$G dedup salida/raw.glb salida/a.glb && $G weld salida/a.glb salida/a.glb
$G meshopt salida/a.glb ../strattos.glb --level high --quantize-normal 12 --quantize-position 15 --quantize-texcoord 14 --quantize-color 8
$G draco salida/a.glb ../strattos-7-di2.glb --quantize-position 14 --quantize-normal 10
cp salida/chain.json ../cadena.json
