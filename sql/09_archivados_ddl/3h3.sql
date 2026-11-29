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
