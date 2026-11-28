SELECT
    p.IDPub,
    p.Texto,
    u.IDU AS IDAutor,
    u.Nombre AS Autor,
    r.Positivas,
    r.Negativas,
    r.Total
FROM Publicacion p
JOIN Usuario u ON u.IDU = p.IDU
JOIN (
    SELECT IDPub,
    SUM(Tipo IN ("Me gusta","Me encanta", "Me asombra", "Me divierte")) AS Positivas,
    SUM(Tipo IN ("Me enoja","Me entristece")) AS Negativas,
    COUNT(*) AS total
    FROM Reaccionar
    GROUP BY IDPub
) r ON r.IDPub = p.IDPub
WHERE r.Positivas > r.Negativas
ORDER BY (r.Positivas - r.Negativas) DESC;