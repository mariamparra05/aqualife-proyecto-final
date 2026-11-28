SELECT 
    c.IDUV ,
    u.Nombre as Vendedor,
    u.Email,
    u.DireccionParticular,
    COUNT(*) AS TotalVentas,
    SUM(c.Cantidad) as ProductosVendidos,
    (SUM(Puntuacion)/ COUNT(Puntuacion)) as Promedio
    FROM Compra c JOIN Usuario u ON c.IDUV=u.IDU
GROUP BY IDUV
HAVING COUNT(c.Puntuacion) > 0
ORDER BY AVG(c.Puntuacion) DESC, COUNT(c.Puntuacion) DESC
LIMIT 5; 