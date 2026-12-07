-- ============================================================================
-- SCRIPT DDL FÍSICO DE BASE DE DATOS - PARQUE SAFARI (RANCAGUA, CHILE)
-- Modelo relacional 3FN + columnas JSON nativas (17 tablas del dominio)
-- Motor: MySQL InnoDB (diseño objetivo MySQL 8.4 LTS / validado en MySQL 8.0.46)
-- Orden estricto de dependencias para ejecución directa sin errores de FK.
-- ============================================================================

CREATE DATABASE IF NOT EXISTS `parque_safari_db`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `parque_safari_db`;

-- 1. Tabla rol
CREATE TABLE `rol` (
  `id_rol` int NOT NULL AUTO_INCREMENT,
  `nombre_rol` varchar(50) NOT NULL,
  `descripcion` varchar(255) NOT NULL,
  PRIMARY KEY (`id_rol`),
  UNIQUE KEY `uq_rol_nombre` (`nombre_rol`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Tabla punto_venta
CREATE TABLE `punto_venta` (
  `id_punto_venta` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `ubicacion` varchar(150) NOT NULL,
  `activo` tinyint(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (`id_punto_venta`),
  UNIQUE KEY `uq_pv_nombre` (`nombre`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Tabla usuario (AbstractBaseUser + RBAC + Baja Lógica RN-01)
-- Nota FK: punto_venta_id usa ON DELETE SET NULL si se desvincula el local base de un trabajador.
CREATE TABLE `usuario` (
  `id_usuario` int NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL DEFAULT 0,
  `username` varchar(60) NOT NULL,
  `nombre_completo` varchar(150) NOT NULL,
  `activo` tinyint(1) NOT NULL DEFAULT 1,
  `habilitado_consumo_interno` tinyint(1) NOT NULL DEFAULT 0,
  `is_staff` tinyint(1) NOT NULL DEFAULT 0,
  `fecha_creacion` datetime(6) NOT NULL,
  `punto_venta_id` int DEFAULT NULL,
  `rol_id` int DEFAULT NULL,
  PRIMARY KEY (`id_usuario`),
  UNIQUE KEY `uq_usuario_username` (`username`),
  KEY `idx_usuario_pv` (`punto_venta_id`),
  KEY `idx_usuario_rol` (`rol_id`),
  CONSTRAINT `fk_usuario_pv` FOREIGN KEY (`punto_venta_id`) REFERENCES `punto_venta` (`id_punto_venta`) ON DELETE SET NULL,
  CONSTRAINT `fk_usuario_rol` FOREIGN KEY (`rol_id`) REFERENCES `rol` (`id_rol`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Tabla producto (RN-05, RN-07)
CREATE TABLE `producto` (
  `id_producto` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(150) NOT NULL,
  `descripcion` longtext NOT NULL,
  `tipo_producto` varchar(30) NOT NULL,
  `precio` decimal(10,2) NOT NULL,
  `activo` tinyint(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (`id_producto`),
  CONSTRAINT `chk_producto_precio` CHECK (`precio` > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Tabla menu
CREATE TABLE `menu` (
  `id_menu` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `activo` tinyint(1) NOT NULL DEFAULT 1,
  `punto_venta_id` int NOT NULL,
  PRIMARY KEY (`id_menu`),
  KEY `idx_menu_pv` (`punto_venta_id`),
  CONSTRAINT `fk_menu_pv` FOREIGN KEY (`punto_venta_id`) REFERENCES `punto_venta` (`id_punto_venta`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Tabla item_menu (Posicionamiento y cartas por local, Req. 5)
CREATE TABLE `item_menu` (
  `id_item_menu` int NOT NULL AUTO_INCREMENT,
  `orden` int unsigned NOT NULL DEFAULT 1,
  `activo` tinyint(1) NOT NULL DEFAULT 1,
  `menu_id` int NOT NULL,
  `producto_id` int NOT NULL,
  PRIMARY KEY (`id_item_menu`),
  UNIQUE KEY `uq_menu_producto` (`menu_id`,`producto_id`),
  KEY `idx_item_producto` (`producto_id`),
  CONSTRAINT `fk_item_menu` FOREIGN KEY (`menu_id`) REFERENCES `menu` (`id_menu`) ON DELETE RESTRICT,
  CONSTRAINT `fk_item_producto` FOREIGN KEY (`producto_id`) REFERENCES `producto` (`id_producto`) ON DELETE RESTRICT,
  CONSTRAINT `chk_item_menu_orden` CHECK (`orden` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Tabla jornada (RN-02, RN-03)
CREATE TABLE `jornada` (
  `id_jornada` int NOT NULL AUTO_INCREMENT,
  `fecha_apertura` datetime(6) NOT NULL,
  `fecha_cierre` datetime(6) DEFAULT NULL,
  `estado` varchar(20) NOT NULL DEFAULT 'ABIERTA',
  `punto_venta_id` int NOT NULL,
  `usuario_apertura_id` int NOT NULL,
  `usuario_cierre_id` int DEFAULT NULL,
  PRIMARY KEY (`id_jornada`),
  KEY `idx_jornada_pv` (`punto_venta_id`),
  KEY `idx_jornada_u_ap` (`usuario_apertura_id`),
  KEY `idx_jornada_u_ci` (`usuario_cierre_id`),
  CONSTRAINT `fk_jornada_pv` FOREIGN KEY (`punto_venta_id`) REFERENCES `punto_venta` (`id_punto_venta`) ON DELETE RESTRICT,
  CONSTRAINT `fk_jornada_u_ap` FOREIGN KEY (`usuario_apertura_id`) REFERENCES `usuario` (`id_usuario`) ON DELETE RESTRICT,
  CONSTRAINT `fk_jornada_u_ci` FOREIGN KEY (`usuario_cierre_id`) REFERENCES `usuario` (`id_usuario`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. Tabla caja (RN-03, RN-04)
CREATE TABLE `caja` (
  `id_caja` int NOT NULL AUTO_INCREMENT,
  `fecha_apertura` datetime(6) NOT NULL,
  `fecha_cierre` datetime(6) DEFAULT NULL,
  `monto_inicial` decimal(10,2) NOT NULL DEFAULT 0.00,
  `monto_final_esperado` decimal(10,2) NOT NULL DEFAULT 0.00,
  `monto_real` decimal(10,2) DEFAULT NULL,
  `diferencia` decimal(10,2) DEFAULT NULL,
  `estado` varchar(20) NOT NULL DEFAULT 'ABIERTA',
  `punto_venta_id` int NOT NULL,
  `usuario_id` int NOT NULL,
  `jornada_id` int NOT NULL,
  PRIMARY KEY (`id_caja`),
  KEY `idx_caja_jornada` (`jornada_id`),
  KEY `idx_caja_pv` (`punto_venta_id`),
  KEY `idx_caja_usuario` (`usuario_id`),
  CONSTRAINT `fk_caja_jornada` FOREIGN KEY (`jornada_id`) REFERENCES `jornada` (`id_jornada`) ON DELETE RESTRICT,
  CONSTRAINT `fk_caja_pv` FOREIGN KEY (`punto_venta_id`) REFERENCES `punto_venta` (`id_punto_venta`) ON DELETE RESTRICT,
  CONSTRAINT `fk_caja_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id_usuario`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. Tabla movimiento_caja
CREATE TABLE `movimiento_caja` (
  `id_movimiento` int NOT NULL AUTO_INCREMENT,
  `tipo_movimiento` varchar(20) NOT NULL,
  `monto` decimal(10,2) NOT NULL,
  `motivo` varchar(255) NOT NULL,
  `fecha_hora` datetime(6) NOT NULL,
  `caja_id` int NOT NULL,
  PRIMARY KEY (`id_movimiento`),
  KEY `idx_mov_caja` (`caja_id`),
  CONSTRAINT `fk_mov_caja` FOREIGN KEY (`caja_id`) REFERENCES `caja` (`id_caja`) ON DELETE RESTRICT,
  CONSTRAINT `chk_mov_monto` CHECK (`monto` > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. Tabla descuento
CREATE TABLE `descuento` (
  `id_descuento` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `porcentaje` decimal(5,2) NOT NULL DEFAULT 0.00,
  `activo` tinyint(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (`id_descuento`),
  CONSTRAINT `chk_desc_pct` CHECK (`porcentaje` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 11. Tabla venta (Transacción ACID, 5 medios de pago incl. CONSUMO_INTERNO)
CREATE TABLE `venta` (
  `id_venta` int NOT NULL AUTO_INCREMENT,
  `fecha_hora` datetime(6) NOT NULL,
  `total` decimal(10,2) NOT NULL DEFAULT 0.00,
  `medio_pago` varchar(25) NOT NULL,
  `modalidad_atencion` varchar(20) NOT NULL DEFAULT 'VENTA_RAPIDA',
  `estado` varchar(20) NOT NULL DEFAULT 'REGISTRADA',
  `caja_id` int NOT NULL,
  `usuario_consumidor_id` int DEFAULT NULL,
  PRIMARY KEY (`id_venta`),
  KEY `idx_venta_caja_fecha` (`caja_id`,`fecha_hora`),
  KEY `idx_venta_consumidor` (`usuario_consumidor_id`),
  CONSTRAINT `fk_venta_caja` FOREIGN KEY (`caja_id`) REFERENCES `caja` (`id_caja`) ON DELETE RESTRICT,
  CONSTRAINT `fk_venta_consumidor` FOREIGN KEY (`usuario_consumidor_id`) REFERENCES `usuario` (`id_usuario`) ON DELETE RESTRICT,
  CONSTRAINT `chk_venta_total` CHECK (`total` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 12. Tabla detalle_venta (Convenios Req. 9 y Observaciones Req. 14)
CREATE TABLE `detalle_venta` (
  `id_detalle_venta` int NOT NULL AUTO_INCREMENT,
  `cantidad` int unsigned NOT NULL DEFAULT 1,
  `precio_original` decimal(10,2) NOT NULL,
  `precio_aplicado` decimal(10,2) NOT NULL,
  `subtotal` decimal(10,2) NOT NULL,
  `observacion` varchar(255) DEFAULT NULL,
  `descuento_id` int DEFAULT NULL,
  `producto_id` int NOT NULL,
  `venta_id` int NOT NULL,
  PRIMARY KEY (`id_detalle_venta`),
  KEY `idx_det_descuento` (`descuento_id`),
  KEY `idx_det_producto` (`producto_id`),
  KEY `idx_det_venta` (`venta_id`),
  CONSTRAINT `fk_det_descuento` FOREIGN KEY (`descuento_id`) REFERENCES `descuento` (`id_descuento`) ON DELETE RESTRICT,
  CONSTRAINT `fk_det_producto` FOREIGN KEY (`producto_id`) REFERENCES `producto` (`id_producto`) ON DELETE RESTRICT,
  CONSTRAINT `fk_det_venta` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`id_venta`) ON DELETE RESTRICT,
  CONSTRAINT `chk_det_cantidad` CHECK (`cantidad` >= 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 13. Tabla pedido (Monitor Cocina KDS FIFO - RN-05, RN-10, Req. 16)
CREATE TABLE `pedido` (
  `id_pedido` int NOT NULL AUTO_INCREMENT,
  `estado` varchar(20) NOT NULL DEFAULT 'PENDIENTE',
  `fecha_registro` datetime(6) NOT NULL,
  `fecha_preparado` datetime(6) DEFAULT NULL,
  `fecha_entrega` datetime(6) DEFAULT NULL,
  `venta_id` int NOT NULL,
  PRIMARY KEY (`id_pedido`),
  UNIQUE KEY `uq_pedido_venta` (`venta_id`),
  KEY `idx_pedido_estado_fecha` (`estado`,`fecha_registro`),
  CONSTRAINT `fk_pedido_venta` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`id_venta`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 14. Tabla mesa (56 mesas A1-H7, series A-E habituales y F-H alta afluencia Req. 6)
CREATE TABLE `mesa` (
  `id_mesa` int NOT NULL AUTO_INCREMENT,
  `numero_mesa` varchar(10) NOT NULL,
  `capacidad` int unsigned NOT NULL DEFAULT 4,
  `activa` tinyint(1) NOT NULL DEFAULT 1,
  `punto_venta_id` int NOT NULL,
  `mesa_principal_id` int DEFAULT NULL,
  PRIMARY KEY (`id_mesa`),
  UNIQUE KEY `uq_pv_numero_mesa` (`punto_venta_id`,`numero_mesa`),
  KEY `idx_mesa_principal` (`mesa_principal_id`),
  CONSTRAINT `fk_mesa_pv` FOREIGN KEY (`punto_venta_id`) REFERENCES `punto_venta` (`id_punto_venta`) ON DELETE RESTRICT,
  CONSTRAINT `fk_mesa_principal` FOREIGN KEY (`mesa_principal_id`) REFERENCES `mesa` (`id_mesa`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `chk_mesa_capacidad` CHECK (`capacidad` >= 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 15. Tabla asignacion_mesa (Reasignación Req. 7 y Liberación RN-09 / Req. 17)
CREATE TABLE `asignacion_mesa` (
  `id_asignacion` int NOT NULL AUTO_INCREMENT,
  `fecha_asignacion` datetime(6) NOT NULL,
  `fecha_liberacion` datetime(6) DEFAULT NULL,
  `estado` varchar(20) NOT NULL DEFAULT 'ACTIVA',
  `venta_id` int NOT NULL,
  `mesa_id` int NOT NULL,
  PRIMARY KEY (`id_asignacion`),
  KEY `idx_asig_venta` (`venta_id`),
  KEY `idx_mesa_estado` (`mesa_id`,`estado`),
  CONSTRAINT `fk_asig_mesa` FOREIGN KEY (`mesa_id`) REFERENCES `mesa` (`id_mesa`) ON DELETE RESTRICT,
  CONSTRAINT `fk_asig_venta` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`id_venta`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 16. Tabla comprobante (3 Tickets Térmicos 80mm + Snapshot JSON No Estructurado)
CREATE TABLE `comprobante` (
  `id_comprobante` int NOT NULL AUTO_INCREMENT,
  `tipo_comprobante` varchar(30) NOT NULL,
  `folio` varchar(30) NOT NULL,
  `fecha_emision` datetime(6) NOT NULL,
  `cantidad_impresiones` int unsigned NOT NULL DEFAULT 1,
  `contenido_original` json NOT NULL,
  `pedido_id` int DEFAULT NULL,
  `venta_id` int NOT NULL,
  PRIMARY KEY (`id_comprobante`),
  UNIQUE KEY `uq_comp_folio` (`folio`),
  KEY `idx_comp_pedido` (`pedido_id`),
  KEY `idx_comp_venta` (`venta_id`),
  CONSTRAINT `fk_comp_pedido` FOREIGN KEY (`pedido_id`) REFERENCES `pedido` (`id_pedido`) ON DELETE RESTRICT,
  CONSTRAINT `fk_comp_venta` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`id_venta`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 17. Tabla registro_auditoria (Bitácora Inmutable con Payload JSON Antes/Después)
-- Nota FK: usuario_id usa ON DELETE SET NULL para preservar la trazabilidad histórica
-- incluso ante intentos fallidos anónimos o depuración administrativa autorizada.
CREATE TABLE `registro_auditoria` (
  `id_registro` int NOT NULL AUTO_INCREMENT,
  `tabla_afectada` varchar(50) NOT NULL,
  `id_registro_afectado` int unsigned NOT NULL,
  `accion` varchar(50) NOT NULL,
  `datos_anteriores` json DEFAULT NULL,
  `datos_nuevos` json DEFAULT NULL,
  `fecha_hora` datetime(6) NOT NULL,
  `usuario_id` int DEFAULT NULL,
  PRIMARY KEY (`id_registro`),
  KEY `idx_audit_fecha` (`fecha_hora`),
  KEY `idx_audit_usuario` (`usuario_id`),
  CONSTRAINT `fk_audit_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id_usuario`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
