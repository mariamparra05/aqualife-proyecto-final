#Tabla de auditoría
CREATE TABLE IF NOT EXISTS Historial_Precios (
    IDHist           INT NOT NULL AUTO_INCREMENT,
    IDProd           INT NOT NULL,
    PrecioAnterior   DECIMAL(10,2) NOT NULL,
    PrecioNuevo      DECIMAL(10,2) NOT NULL,
    PorcentajeCambio DECIMAL(10,2) NULL,
    FechaHora        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    Usuario          VARCHAR(100) NOT NULL,
    PRIMARY KEY (IDHist),
    INDEX idx_hist_prod (IDProd, FechaHora),
    FOREIGN KEY (IDProd) REFERENCES Producto(IDProd)
        ON DELETE RESTRICT ON UPDATE CASCADE
);
#Trigger
DROP TRIGGER IF EXISTS trg_auditoria_precio;

DELIMITER $$
CREATE TRIGGER trg_auditoria_precio
AFTER UPDATE ON Producto
FOR EACH ROW
BEGIN
    IF OLD.Precio <> NEW.Precio THEN
        INSERT INTO Historial_Precios
            (IDProd, PrecioAnterior, PrecioNuevo, PorcentajeCambio, Usuario)
        VALUES (
            NEW.IDProd,
            ROUND(OLD.Precio, 2),
            ROUND(NEW.Precio, 2),
            CASE
                WHEN OLD.Precio = 0 THEN NULL
                ELSE ROUND((NEW.Precio - OLD.Precio) / OLD.Precio * 100, 2)
            END,
            COALESCE(@usuario_app, CURRENT_USER())
        );
    END IF;
END$$
DELIMITER ;
