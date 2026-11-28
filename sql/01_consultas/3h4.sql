WITH rango AS (
    SELECT MIN(Fecha) AS mn, MAX(Fecha) AS mx FROM Compra
),
eventos AS (
    SELECT c.IDU, c.IDProd, c.Fecha
    FROM Contribucion c
    JOIN v_especies_influencer s ON s.IDU = c.IDU AND s.IDProd = c.IDProd
    CROSS JOIN rango r
    WHERE c.Fecha >= r.mn + INTERVAL 14 DAY
      AND c.Fecha <= r.mx - INTERVAL 14 DAY
),
ventas AS (
    SELECT
        ev.IDU,
        COUNT(DISTINCT ev.IDProd, ev.Fecha) AS Eventos,
        SUM(CASE WHEN cp.Fecha < ev.Fecha THEN cp.Cantidad ELSE 0 END) AS VentasAntes,
        SUM(CASE WHEN cp.Fecha > ev.Fecha THEN cp.Cantidad ELSE 0 END) AS VentasDespues
    FROM eventos ev
    LEFT JOIN Compra cp
           ON cp.IDProd = ev.IDProd
          AND cp.Fecha BETWEEN ev.Fecha - INTERVAL 14 DAY
                           AND ev.Fecha + INTERVAL 14 DAY
          AND cp.Fecha <> ev.Fecha
    GROUP BY ev.IDU
),
reactores AS (
    SELECT p.IDU AS IDInfluencer, r.IDU AS IDReactor, MIN(r.Fecha) AS PrimeraReaccion
    FROM Reaccionar r
    JOIN Publicacion p ON p.IDPub = r.IDPub
    JOIN v_influencers i ON i.IDU = p.IDU
    WHERE r.IDU <> p.IDU
    GROUP BY p.IDU, r.IDU
),
totales AS (
    SELECT IDInfluencer, COUNT(*) AS Reactores
    FROM reactores
    GROUP BY IDInfluencer
),
conv AS (
    SELECT re.IDInfluencer, COUNT(DISTINCT re.IDReactor) AS Convertidos
    FROM reactores re
    JOIN v_especies_influencer s ON s.IDU = re.IDInfluencer
    JOIN Compra cp
           ON cp.IDUC = re.IDReactor
          AND cp.IDProd = s.IDProd
          AND cp.Fecha > re.PrimeraReaccion
    GROUP BY re.IDInfluencer
),
esp AS (
    SELECT s.IDU,
           GROUP_CONCAT(CONCAT(e.NombreComun, ' (', s.IDProd, ')')
                        ORDER BY s.Puesto SEPARATOR ', ') AS EspeciesPrincipales
    FROM v_especies_influencer s
    JOIN Especie e ON e.IDProd = s.IDProd
    GROUP BY s.IDU
)
SELECT
    i.IDU,
    i.Nombre AS Influencer,
    i.PuntosReacciones,
    i.PuntosComentarios,
    i.PuntajeInteracciones,
    esp.EspeciesPrincipales,
    COALESCE(v.Eventos, 0)       AS EventosAnalizados,
    COALESCE(v.VentasAntes, 0)   AS VentasAntes,
    COALESCE(v.VentasDespues, 0) AS VentasDespues,
    ROUND((v.VentasDespues - v.VentasAntes) / NULLIF(v.VentasAntes, 0) * 100, 2)
                                 AS IncrementoPct,
    t.Reactores,
    COALESCE(cv.Convertidos, 0)  AS Convertidos,
    ROUND(COALESCE(cv.Convertidos, 0) / NULLIF(t.Reactores, 0) * 100, 2)
                                 AS TasaConversionPct
FROM v_influencers i
LEFT JOIN esp     ON esp.IDU = i.IDU
LEFT JOIN ventas v ON v.IDU = i.IDU
LEFT JOIN totales t ON t.IDInfluencer = i.IDU
LEFT JOIN conv cv ON cv.IDInfluencer = i.IDU
ORDER BY i.PuntajeInteracciones DESC, i.IDU;
