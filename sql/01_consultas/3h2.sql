WITH inter AS (
    SELECT c.IDU, c.IDProd, COUNT(*) AS Contribuciones, 0 AS Compras
    FROM Contribucion c
    JOIN v_influencers i ON i.IDU = c.IDU
    GROUP BY c.IDU, c.IDProd

    UNION ALL

    SELECT cp.IDUC AS IDU, cp.IDProd, 0 AS Contribuciones, COUNT(*) AS Compras
    FROM Compra cp
    JOIN Especie e ON e.IDProd = cp.IDProd
    JOIN v_influencers i ON i.IDU = cp.IDUC
    GROUP BY cp.IDUC, cp.IDProd
),
agg AS (
    SELECT IDU, IDProd,
           SUM(Contribuciones) AS Contribuciones,
           SUM(Compras)        AS Compras,
           SUM(Contribuciones) + SUM(Compras) AS Interacciones
    FROM inter
    GROUP BY IDU, IDProd
),
rk AS (
    SELECT agg.*,
           ROW_NUMBER() OVER (PARTITION BY IDU
                              ORDER BY Interacciones DESC, IDProd) AS Puesto
    FROM agg
)
SELECT
    i.IDU,
    i.Nombre AS Influencer,
    i.PuntajeInteracciones,
    rk.Puesto,
    rk.IDProd,
    e.NombreComun,
    e.Categoria,
    rk.Contribuciones,
    rk.Compras,
    rk.Interacciones
FROM rk
JOIN v_influencers i ON i.IDU = rk.IDU
JOIN Especie e ON e.IDProd = rk.IDProd
WHERE rk.Puesto <= 3
ORDER BY i.PuntajeInteracciones DESC, i.IDU, rk.Puesto;
