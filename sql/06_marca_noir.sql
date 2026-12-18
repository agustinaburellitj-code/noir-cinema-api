-- Actualiza únicamente las sucursales originales; no modifica IDs ni relaciones.
USE cine_paradiso;
UPDATE locales SET nombre = REPLACE(nombre, 'Cine Paradiso', 'NOIR Cinema') WHERE nombre IN ('Cine Paradiso Centro', 'Cine Paradiso Norte', 'Cine Paradiso Puerto');
UPDATE servicios SET nombre = 'Combo NOIR' WHERE nombre = 'Combo Paradiso';
