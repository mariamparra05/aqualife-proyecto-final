
cd "$(dirname "$0")"   
CONT=aqualife_mysql
run() { echo ">> $1"; docker exec -i $CONT mysql -uroot -proot --default-character-set=utf8mb4 AquaLife < "$1"; }
run 05_mejoras_diseno.sql
run 02_trigger_historial_precios.sql
run 03_sp_analisis_usuario.sql
run 04_hilos_comentarios.sql
run 07_vistas_3h.sql
[ "$1" = "--pruebas" ] && run 06_casos_prueba_3i.sql
echo "Listo."
