WITH base AS (
    SELECT
        e.IDTA,
        e.IDProd,
        e.NombreComun,
        e.Categoria,
        COUNT(*) AS n
    FROM Contribucion c
    JOIN Especie e ON e.IDProd = c.IDProd
    GROUP BY e.IDTA, e.IDProd, e.NombreComun, e.Categoria
),
total_agua AS (
    SELECT IDTA, SUM(n) AS TotalContribuciones
    FROM base
    GROUP BY IDTA
),
top_especie AS (
    SELECT
        IDTA, IDProd, NombreComun, n,
        ROW_NUMBER() OVER (PARTITION BY IDTA ORDER BY n DESC, IDProd) AS rn
    FROM base
),
cat AS (
    SELECT IDTA, Categoria, SUM(n) AS n
    FROM base
    GROUP BY IDTA, Categoria
),
top_cat AS (
    SELECT
        IDTA, Categoria, n,
        ROW_NUMBER() OVER (PARTITION BY IDTA ORDER BY n DESC, Categoria) AS rn
    FROM cat
)
SELECT
    ta.IDTA,
    ta.Tipo AS TipoAgua,
    t.TotalContribuciones,
    ROUND(100 * t.TotalContribuciones / SUM(t.TotalContribuciones) OVER (), 2) AS Porcentaje,
    te.IDProd AS IDEspecieTop,
    te.NombreComun AS EspecieMasPopular,
    te.n AS ContribucionesEspecie,
    tc.Categoria AS CategoriaMasPopular,
    tc.n AS ContribucionesCategoria
FROM total_agua t
JOIN TipoAgua ta ON ta.IDTA = t.IDTA
JOIN top_especie te ON te.IDTA = t.IDTA AND te.rn = 1
JOIN top_cat tc ON tc.IDTA = t.IDTA AND tc.rn = 1
ORDER BY t.TotalContribuciones DESC;