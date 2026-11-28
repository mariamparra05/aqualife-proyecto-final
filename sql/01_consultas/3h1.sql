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
