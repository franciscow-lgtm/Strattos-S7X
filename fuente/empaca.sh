#!/bin/sh
# Comprime lo exportado: strattos.glb y atril.glb para el visor, strattos-7-di2.glb para otros programas
set -e
G=node_modules/.bin/gltf-transform
(set -e; $G dedup salida/raw.glb salida/a.glb; $G weld salida/a.glb salida/a.glb; $G meshopt salida/a.glb ../strattos.glb --level high --quantize-normal 12 --quantize-position 15 --quantize-texcoord 14 --quantize-color 8) >/dev/null & p=$!
(set -e; $G dedup salida/atril_raw.glb salida/b.glb; $G weld salida/b.glb salida/b.glb; $G meshopt salida/b.glb ../atril.glb --level high --quantize-normal 10 --quantize-position 14) >/dev/null & q=$!
$G draco salida/gris.glb ../strattos-7-di2.glb --quantize-position 14 --quantize-normal 10 >/dev/null
wait $p; wait $q; cp salida/chain.json ../cadena.json
