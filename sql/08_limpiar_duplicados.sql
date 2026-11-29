-- Limpieza para bases de datos donde se ejecutaron 3f.sql o 3g.sql desde el Selector de consultas.
USE AquaLife;
-- 3f.sql creaba un segundo trigger (trg_auditoria_precio) que duplicaba cada fila del historial.
DROP TRIGGER IF EXISTS trg_auditoria_precio;
-- Si el historial solo contiene pruebas, se puede vaciar para empezar limpio:
-- TRUNCATE TABLE Historial_Precios;
-- 3g.sql reemplazaba sp_analisis_usuario por otra version; para recuperar la correcta (la de 03_...) volver a cargar 03_sp_analisis_usuario.sql
