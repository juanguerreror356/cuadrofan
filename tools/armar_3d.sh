#!/usr/bin/env bash
# Arma los programas 3D (recorrido y visor). Necesita una carpeta con: npm i three@0.188 esbuild
# Uso: tools/armar_3d.sh CARPETA_NPM
set -e; N="$1"; cd "$(dirname "$0")/.."; export NODE_PATH="$N/node_modules"; B="$N/node_modules/.bin/esbuild"
"$B" prototipos/recorrido-3d/fuente/viaje.js --bundle --minify --format=esm --outfile=prototipos/recorrido-3d/viaje.js
"$B" fuente_home/visor3d/visor.js --bundle --minify --format=esm --outfile=fuente_home/js/cuadrofan-visor3d.js
