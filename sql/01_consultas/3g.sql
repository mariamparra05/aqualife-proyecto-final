DROP PROCEDURE IF EXISTS sp_analisis_usuario;

DELIMITER $$
CREATE PROCEDURE sp_analisis_usuario(
    IN p_idu INT,
    IN p_ini DATE,
    IN p_fin DATE
)
BEGIN
    IF p_ini > p_fin THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'La fecha inicial no puede ser posterior a la final';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM Usuario WHERE IDU = p_idu) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El usuario no existe';
    END IF;

    SELECT
        p_idu AS IDUsuario,
        (SELECT Nombre FROM Usuario WHERE IDU = p_idu) AS Nombre,
        (SELECT COUNT(*) FROM Publicacion WHERE IDU = p_idu)
            AS TotalPublicaciones_Historico,
        (SELECT COUNT(*) FROM Reaccionar
          WHERE IDU = p_idu AND Fecha BETWEEN p_ini AND p_fin)
            AS ReaccionesDadas,
        (SELECT COUNT(*) FROM Reaccionar r
          JOIN Publicacion p ON p.IDPub = r.IDPub
          WHERE p.IDU = p_idu AND r.Fecha BETWEEN p_ini AND p_fin)
            AS ReaccionesRecibidas,
        (SELECT COUNT(*) FROM Comentar WHERE IDU = p_idu)
            AS TotalComentarios_Historico,
        (SELECT COUNT(*) FROM Compra
      WHERE IDUC = p_idu AND Fecha BETWEEN p_ini AND p_fin)
            AS TotalCompras,
        (SELECT COALESCE(SUM(Precio * Cantidad), 0) FROM Compra
          WHERE IDUC = p_idu AND Fecha BETWEEN p_ini AND p_fin)
            AS MontoGastado,
        (SELECT COUNT(*) FROM Contribucion
          WHERE IDU = p_idu AND Fecha BETWEEN p_ini AND p_fin)
            AS TotalContribuciones,
        (SELECT CONCAT(e.NombreComun, ' (ID ', e.IDProd, ')')
           FROM Compra c JOIN Especie e ON e.IDProd = c.IDProd
          WHERE c.IDUC = p_idu AND c.Fecha BETWEEN p_ini AND p_fin
          GROUP BY e.IDProd, e.NombreComun
          ORDER BY SUM(c.Cantidad) DESC, e.IDProd
          LIMIT 1)
            AS EspecieMasComprada,
        (SELECT CONCAT(e.NombreComun, ' (ID ', e.IDProd, ')')
           FROM Contribucion c JOIN Especie e ON e.IDProd = c.IDProd
          WHERE c.IDU = p_idu AND c.Fecha BETWEEN p_ini AND p_fin
          GROUP BY e.IDProd, e.NombreComun
          ORDER BY COUNT(*) DESC, e.IDProd
          LIMIT 1)
            AS EspecieMasContribuida;
END$$
DELIMITER ;

