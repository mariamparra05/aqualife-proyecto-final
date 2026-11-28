SELECT 
    p.IDPub,
    p.IDV,
    p.Texto,
    u.IDU AS IDAutor,
    u.Nombre AS Autor,
    u.Email AS EmailAutor,
    r.TotalReacciones
    FROM Publicacion p 
    JOIN Usuario u ON u.IDU=p.IDU
    LEFT JOIN
        (SELECT IDPub, COUNT(*) AS TotalReacciones
        FROM Reaccionar
        GROUP BY IDPub) r ON r.IDPub=p.IDPub
    ORDER BY TotalReacciones DESC    
    LIMIT 5;