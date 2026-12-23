#!/usr/bin/env bash
# Cambia el código de autorización de Mercado Libre por un permiso temporal.
# Se corre en el computador de Sebastián. No guarda nada en disco.
set -euo pipefail
APP=7862175718157976
VUELTA=https://github.com/juanguerreror356/cuadrofan
read -rp "Pega la dirección completa de GitHub (o solo el código): " codigo
codigo=${codigo##*code=}; codigo=${codigo%%&*}
read -rsp "Pega el Client Secret (no se ve mientras lo pegas): " clave; echo
# Los datos van por la entrada estándar para que no aparezcan en la lista de procesos.
r=$(printf 'grant_type=authorization_code&client_id=%s&client_secret=%s&code=%s&redirect_uri=%s' "$APP" "$clave" "$codigo" "$VUELTA" |
  curl -sS -X POST https://api.mercadolibre.com/oauth/token -H 'accept: application/json' -H 'content-type: application/x-www-form-urlencoded' --data-binary @-)
unset clave
permiso=$(printf '%s' "$r" | sed -n 's/.*"access_token" *: *"\([^"]*\)".*/\1/p')
if [ -z "$permiso" ]; then
  echo "No funcionó. Mercado Libre respondió:"; printf '%s\n' "$r"; exit 1
fi
printf '\nListo. Copia esta línea en Network secrets. No la mandes por el chat:\n\nBearer %s\n' "$permiso"
