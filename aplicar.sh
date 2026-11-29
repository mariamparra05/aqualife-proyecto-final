#!/bin/sh
# Aplica el parche (solo anade o corrige; no toca el MERX ni el codigo que ya funciona).
# Ejecutar desde la raiz del repositorio:   sh parche/aplicar.sh
set -e
cd "$(dirname "$0")/.."
echo "Quitando de sql/01_consultas lo que no es una consulta o esta equivocado (3c, 3f, 3g, 3h1, 3h3) ..."
for f in 3c 3f 3g 3h1 3h3; do rm -f "sql/01_consultas/$f.sql"; done
echo "Copiando archivos ..."
cp -r parche/sql/. sql/
[ -d parche/pruebas ] && mkdir -p pruebas && cp -r parche/pruebas/. pruebas/
[ -d parche/app ] && cp -r parche/app/. app/
[ -d parche/.streamlit ] && mkdir -p .streamlit && cp -r parche/.streamlit/. .streamlit/
[ -d parche/nosql ] && cp -r parche/nosql/. nosql/
[ -d parche/docs ] && cp -r parche/docs/. docs/
echo "Listo. Revisa con git status y borra la carpeta parche/ (rm -r parche)."
