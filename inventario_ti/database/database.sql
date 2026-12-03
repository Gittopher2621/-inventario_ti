-- Mini inventario de TI
-- Proyecto de Base de Datos - MariaDB
-- Correr como root en HeidiSQL (F9)

DROP DATABASE IF EXISTS inventario_ti;
CREATE DATABASE inventario_ti
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE inventario_ti;

-- ===== TABLAS =====

-- categorias de los productos
CREATE TABLE categorias (
  id_categoria  INT AUTO_INCREMENT PRIMARY KEY,
  nombre        VARCHAR(50)  NOT NULL,
  prefijo       CHAR(3)      NOT NULL,  -- para el codigo de los productos (RED, CAB...)
  descripcion   VARCHAR(150) NULL,
  CONSTRAINT uq_categorias_nombre  UNIQUE (nombre),
  CONSTRAINT uq_categorias_prefijo UNIQUE (prefijo),
  CONSTRAINT chk_categorias_nombre  CHECK (CHAR_LENGTH(TRIM(nombre)) >= 2),
  CONSTRAINT chk_categorias_prefijo CHECK (CAST(prefijo AS BINARY) REGEXP '^[A-Z]{3}$')
) ENGINE = InnoDB;

-- productos del inventario
CREATE TABLE productos (
  id_producto   INT AUTO_INCREMENT PRIMARY KEY,
  codigo        VARCHAR(20)   NOT NULL DEFAULT '',  -- lo genera el trigger
  nombre        VARCHAR(100)  NOT NULL,
  precio        DECIMAL(10,2) NOT NULL,
  stock         INT           NOT NULL DEFAULT 0,
  stock_minimo  INT           NOT NULL DEFAULT 5,
  id_categoria  INT           NOT NULL,
  creado_en     DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT uq_productos_codigo   UNIQUE (codigo),
  CONSTRAINT chk_productos_nombre  CHECK (CHAR_LENGTH(TRIM(nombre)) >= 2),
  CONSTRAINT chk_productos_precio  CHECK (precio > 0),
  CONSTRAINT chk_productos_stock   CHECK (stock >= 0),
  CONSTRAINT chk_productos_minimo  CHECK (stock_minimo >= 0),
  CONSTRAINT fk_productos_categoria
    FOREIGN KEY (id_categoria) REFERENCES categorias (id_categoria)
    ON UPDATE CASCADE
    ON DELETE RESTRICT  -- no deja borrar una categoria con productos
) ENGINE = InnoDB;

CREATE INDEX idx_productos_nombre ON productos (nombre);

-- entradas y salidas de cada producto
CREATE TABLE movimientos (
  id_movimiento INT AUTO_INCREMENT PRIMARY KEY,
  id_producto   INT          NOT NULL,
  tipo          ENUM('ENTRADA','SALIDA') NOT NULL,
  cantidad      INT          NOT NULL,
  fecha         DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  nota          VARCHAR(150) NULL,
  CONSTRAINT chk_movimientos_cantidad CHECK (cantidad > 0),
  CONSTRAINT fk_movimientos_producto
    FOREIGN KEY (id_producto) REFERENCES productos (id_producto)
    ON UPDATE CASCADE
    ON DELETE RESTRICT  -- no deja borrar un producto con historial
) ENGINE = InnoDB;

-- registro de cambios (sin FK para no perder el historial)
CREATE TABLE auditoria (
  id_auditoria  INT AUTO_INCREMENT PRIMARY KEY,
  usuario       VARCHAR(50)  NOT NULL,
  accion        ENUM('INSERT','UPDATE','DELETE') NOT NULL,
  tabla         VARCHAR(30)  NOT NULL,
  id_registro   INT          NOT NULL,
  fecha         DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  detalle       VARCHAR(255) NULL
) ENGINE = InnoDB;

-- ===== DATOS DE PRUEBA =====
-- van antes de los triggers para que la auditoria empiece vacia

INSERT INTO categorias (nombre, prefijo, descripcion) VALUES
  ('Cables y conectores', 'CAB', 'Patch cords, conectores RJ45, cables HDMI y USB'),
  ('Redes',               'RED', 'Switches, routers, access points y tarjetas de red'),
  ('Periféricos',         'PER', 'Mouses, teclados, audífonos y webcams'),
  ('Almacenamiento',      'ALM', 'Memorias USB, discos SSD y discos externos'),
  ('Herramientas',        'HER', 'Ponchadoras, testers y kits de mantenimiento');

INSERT INTO productos (codigo, nombre, precio, stock, stock_minimo, id_categoria) VALUES
  ('CAB-001', 'Patch cord Cat6 1 m',          2.50,  40, 20, 1),
  ('CAB-002', 'Conector RJ45 Cat6 (bolsa 50)', 8.75,   3,  5, 1),
  ('CAB-003', 'Cable HDMI 2 m',                6.00,  12,  5, 1),
  ('RED-001', 'Switch 8 puertos Gigabit',     24.90,   6,  3, 2),
  ('RED-002', 'Access point Wi-Fi 6',         79.00,   2,  2, 2),
  ('RED-003', 'Router empresarial',          145.00,   4,  2, 2),
  ('PER-001', 'Mouse USB óptico',              7.50,  25, 10, 3),
  ('PER-002', 'Teclado USB en español',       12.00,  18, 10, 3),
  ('ALM-001', 'Memoria USB 32 GB',             6.25,   4, 10, 4),
  ('ALM-002', 'Disco SSD 480 GB',             38.00,   9,  3, 4),
  ('HER-001', 'Ponchadora RJ45',              15.50,   5,  2, 5),
  ('HER-002', 'Tester de cable de red',       11.90,   1,  2, 5);

INSERT INTO movimientos (id_producto, tipo, cantidad, fecha, nota) VALUES
  (1,  'ENTRADA', 50, '2026-11-02 09:15:00', 'Compra a proveedor'),
  (1,  'SALIDA',  10, '2026-11-10 14:30:00', 'Cableado oficina 2'),
  (2,  'SALIDA',   4, '2026-11-12 10:00:00', 'Instalación laboratorio'),
  (7,  'ENTRADA', 30, '2026-11-15 08:45:00', 'Reposición trimestral'),
  (7,  'SALIDA',   5, '2026-11-20 16:10:00', 'Entrega a contabilidad'),
  (9,  'SALIDA',   6, '2026-11-24 11:20:00', 'Préstamo a docentes'),
  (12, 'SALIDA',   1, '2026-11-27 13:05:00', 'Asignado a técnico de turno');

-- ===== TRIGGERS =====
-- guardan en auditoria quien hizo cada cambio (USER())

DELIMITER $$

CREATE TRIGGER trg_categorias_ai AFTER INSERT ON categorias
FOR EACH ROW
BEGIN
  INSERT INTO auditoria (usuario, accion, tabla, id_registro, detalle)
  VALUES (SUBSTRING_INDEX(USER(), '@', 1), 'INSERT', 'categorias',
          NEW.id_categoria, CONCAT('Nueva categoría: ', NEW.nombre, ' (', NEW.prefijo, ')'));
END$$

CREATE TRIGGER trg_categorias_au AFTER UPDATE ON categorias
FOR EACH ROW
BEGIN
  INSERT INTO auditoria (usuario, accion, tabla, id_registro, detalle)
  VALUES (SUBSTRING_INDEX(USER(), '@', 1), 'UPDATE', 'categorias',
          NEW.id_categoria, CONCAT('Nombre: ', OLD.nombre, ' -> ', NEW.nombre));
END$$

CREATE TRIGGER trg_categorias_ad AFTER DELETE ON categorias
FOR EACH ROW
BEGIN
  INSERT INTO auditoria (usuario, accion, tabla, id_registro, detalle)
  VALUES (SUBSTRING_INDEX(USER(), '@', 1), 'DELETE', 'categorias',
          OLD.id_categoria, CONCAT('Categoría eliminada: ', OLD.nombre));
END$$

-- genera el codigo del producto segun la categoria: RED-001, RED-002...
CREATE TRIGGER trg_productos_bi BEFORE INSERT ON productos
FOR EACH ROW
BEGIN
  DECLARE v_prefijo CHAR(3);
  DECLARE v_numero INT;

  IF NEW.codigo IS NULL OR NEW.codigo = '' THEN
    SELECT prefijo INTO v_prefijo
      FROM categorias
     WHERE id_categoria = NEW.id_categoria;

    SELECT COALESCE(MAX(CAST(SUBSTRING(codigo, 5) AS UNSIGNED)), 0) + 1 INTO v_numero
      FROM productos
     WHERE codigo LIKE CONCAT(v_prefijo, '-%');

    SET NEW.codigo = CONCAT(v_prefijo, '-', IF(v_numero < 1000, LPAD(v_numero, 3, '0'), v_numero));
  END IF;
END$$

CREATE TRIGGER trg_productos_ai AFTER INSERT ON productos
FOR EACH ROW
BEGIN
  INSERT INTO auditoria (usuario, accion, tabla, id_registro, detalle)
  VALUES (SUBSTRING_INDEX(USER(), '@', 1), 'INSERT', 'productos',
          NEW.id_producto, CONCAT('Nuevo producto: ', NEW.codigo, ' - ', NEW.nombre));
END$$

CREATE TRIGGER trg_productos_au AFTER UPDATE ON productos
FOR EACH ROW
BEGIN
  INSERT INTO auditoria (usuario, accion, tabla, id_registro, detalle)
  VALUES (SUBSTRING_INDEX(USER(), '@', 1), 'UPDATE', 'productos',
          NEW.id_producto,
          CONCAT(NEW.codigo, ' | stock: ', OLD.stock, ' -> ', NEW.stock,
                 ' | precio: ', OLD.precio, ' -> ', NEW.precio));
END$$

CREATE TRIGGER trg_productos_ad AFTER DELETE ON productos
FOR EACH ROW
BEGIN
  INSERT INTO auditoria (usuario, accion, tabla, id_registro, detalle)
  VALUES (SUBSTRING_INDEX(USER(), '@', 1), 'DELETE', 'productos',
          OLD.id_producto, CONCAT('Producto eliminado: ', OLD.codigo, ' - ', OLD.nombre));
END$$

-- cada movimiento actualiza el stock
-- si la salida deja el stock en negativo, el CHECK lo rechaza
CREATE TRIGGER trg_movimientos_ai AFTER INSERT ON movimientos
FOR EACH ROW
BEGIN
  UPDATE productos
     SET stock = stock + IF(NEW.tipo = 'ENTRADA', NEW.cantidad, -NEW.cantidad)
   WHERE id_producto = NEW.id_producto;

  INSERT INTO auditoria (usuario, accion, tabla, id_registro, detalle)
  VALUES (SUBSTRING_INDEX(USER(), '@', 1), 'INSERT', 'movimientos',
          NEW.id_movimiento,
          CONCAT(NEW.tipo, ' de ', NEW.cantidad, ' unidad(es) del producto #', NEW.id_producto));
END$$

DELIMITER ;

-- ===== ROLES Y USUARIOS =====
-- la app nunca se conecta con root
-- se crean para localhost y 127.0.0.1 por si acaso

DROP USER IF EXISTS 'admin_app'@'localhost', 'admin_app'@'127.0.0.1';
DROP USER IF EXISTS 'viewer_app'@'localhost', 'viewer_app'@'127.0.0.1';
DROP ROLE IF EXISTS rol_administrador;
DROP ROLE IF EXISTS rol_lector;

-- rol administrador: CRUD completo
CREATE ROLE rol_administrador;
GRANT SELECT, INSERT, UPDATE, DELETE ON inventario_ti.* TO rol_administrador;

-- rol lector: solo consulta
CREATE ROLE rol_lector;
GRANT SELECT ON inventario_ti.* TO rol_lector;

-- admin_app
CREATE USER 'admin_app'@'localhost' IDENTIFIED BY 'Inv#Admin2026!TI';
CREATE USER 'admin_app'@'127.0.0.1' IDENTIFIED BY 'Inv#Admin2026!TI';
GRANT rol_administrador TO 'admin_app'@'localhost', 'admin_app'@'127.0.0.1';
SET DEFAULT ROLE rol_administrador FOR 'admin_app'@'localhost';
SET DEFAULT ROLE rol_administrador FOR 'admin_app'@'127.0.0.1';

-- viewer_app
CREATE USER 'viewer_app'@'localhost' IDENTIFIED BY 'Inv#Lector2026!TI';
CREATE USER 'viewer_app'@'127.0.0.1' IDENTIFIED BY 'Inv#Lector2026!TI';
GRANT rol_lector TO 'viewer_app'@'localhost', 'viewer_app'@'127.0.0.1';
SET DEFAULT ROLE rol_lector FOR 'viewer_app'@'localhost';
SET DEFAULT ROLE rol_lector FOR 'viewer_app'@'127.0.0.1';

FLUSH PRIVILEGES;

-- ===== VERIFICACION =====

SHOW GRANTS FOR rol_administrador;
SHOW GRANTS FOR rol_lector;
SHOW GRANTS FOR 'admin_app'@'localhost';
SHOW GRANTS FOR 'viewer_app'@'localhost';

SELECT p.codigo, p.nombre, c.nombre AS categoria, p.stock, p.stock_minimo,
       IF(p.stock <= p.stock_minimo, 'STOCK BAJO', 'OK') AS estado
  FROM productos p
  JOIN categorias c ON c.id_categoria = p.id_categoria
 ORDER BY estado DESC, p.nombre;
