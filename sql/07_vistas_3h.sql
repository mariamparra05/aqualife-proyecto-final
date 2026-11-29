-- Vistas que usan las consultas 3h2 y 3h4. Se cargan una vez (sql/cargar_sql.sh las ejecuta).
USE AquaLife;

CREATE OR REPLACE VIEW v_influencers AS
SELECT
    u.IDU,
    u.Nombre,
    u.Email,
    COALESCE(rx.puntos, 0) AS PuntosReacciones,
    COALESCE(cm.n, 0) * 2  AS PuntosComentarios,
    COALESCE(rx.puntos, 0) + COALESCE(cm.n, 0) * 2  AS PuntajeInteracciones
FROM Usuario u
LEFT JOIN (
    SELECT p.IDU,
           SUM(CASE r.Tipo
                   WHEN 'Me gusta'   THEN 1
                   WHEN 'Me encanta' THEN 2
                   WHEN 'Me asombra' THEN 1.5
                   ELSE 0
               END) AS puntos
    FROM Reaccionar r
    JOIN Publicacion p ON p.IDPub = r.IDPub
    WHERE r.IDU <> p.IDU
    GROUP BY p.IDU
) rx ON rx.IDU = u.IDU
LEFT JOIN (
    SELECT p.IDU, COUNT(*) AS n
    FROM Comentar c
    JOIN Publicacion p ON p.IDPub = c.IDPub
    WHERE c.IDU <> p.IDU
    GROUP BY p.IDU
) cm ON cm.IDU = u.IDU
ORDER BY PuntajeInteracciones DESC, u.IDU
LIMIT 5;


CREATE OR REPLACE VIEW v_especies_influencer AS
SELECT rk.IDU, rk.IDProd, rk.Puesto, rk.Contribuciones, rk.Compras, rk.Interacciones
FROM (
    SELECT agg.*,
           ROW_NUMBER() OVER (PARTITION BY IDU
                              ORDER BY Interacciones DESC, IDProd) AS Puesto
    FROM (
        SELECT IDU, IDProd,
               SUM(Contribuciones) AS Contribuciones,
               SUM(Compras)        AS Compras,
               SUM(Contribuciones) + SUM(Compras) AS Interacciones
        FROM (
            SELECT c.IDU, c.IDProd, COUNT(*) AS Contribuciones, 0 AS Compras
            FROM Contribucion c
            JOIN v_influencers i ON i.IDU = c.IDU
            GROUP BY c.IDU, c.IDProd

            UNION ALL

            SELECT cp.IDUC, cp.IDProd, 0, COUNT(*)
            FROM Compra cp
            JOIN Especie e ON e.IDProd = cp.IDProd
            JOIN v_influencers i ON i.IDU = cp.IDUC
            GROUP BY cp.IDUC, cp.IDProd
        ) inter
        GROUP BY IDU, IDProd
    ) agg
) rk
WHERE rk.Puesto <= 3;

