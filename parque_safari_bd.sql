-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: parque_safari_db
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `asignacion_mesa`
--

DROP TABLE IF EXISTS `asignacion_mesa`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `asignacion_mesa` (
  `id_asignacion` int NOT NULL AUTO_INCREMENT,
  `fecha_asignacion` datetime(6) NOT NULL,
  `fecha_liberacion` datetime(6) DEFAULT NULL,
  `estado` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `venta_id` int NOT NULL,
  `mesa_id` int NOT NULL,
  PRIMARY KEY (`id_asignacion`),
  KEY `asignacion_mesa_venta_id_841de80f_fk_venta_id_venta` (`venta_id`),
  KEY `idx_mesa_estado` (`mesa_id`,`estado`),
  CONSTRAINT `asignacion_mesa_mesa_id_0d4bbca5_fk_mesa_id_mesa` FOREIGN KEY (`mesa_id`) REFERENCES `mesa` (`id_mesa`),
  CONSTRAINT `asignacion_mesa_venta_id_841de80f_fk_venta_id_venta` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`id_venta`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `asignacion_mesa`
--

LOCK TABLES `asignacion_mesa` WRITE;
/*!40000 ALTER TABLE `asignacion_mesa` DISABLE KEYS */;
INSERT INTO `asignacion_mesa` VALUES (1,'2026-11-20 17:18:45.869092','2026-11-25 13:35:04.995468','LIBERADA',1,31),(2,'2026-11-20 17:19:39.416283','2026-11-25 13:35:04.995468','LIBERADA',2,1),(3,'2026-11-25 14:00:05.077472','2026-11-25 13:40:04.995468','LIBERADA',5,1),(4,'2026-11-25 14:00:05.103468','2026-11-25 13:40:04.995468','LIBERADA',6,8);
/*!40000 ALTER TABLE `asignacion_mesa` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group_permissions`
--

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=89 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES (1,'Can add log entry',1,'add_logentry'),(2,'Can change log entry',1,'change_logentry'),(3,'Can delete log entry',1,'delete_logentry'),(4,'Can view log entry',1,'view_logentry'),(5,'Can add permission',2,'add_permission'),(6,'Can change permission',2,'change_permission'),(7,'Can delete permission',2,'delete_permission'),(8,'Can view permission',2,'view_permission'),(9,'Can add group',3,'add_group'),(10,'Can change group',3,'change_group'),(11,'Can delete group',3,'delete_group'),(12,'Can view group',3,'view_group'),(13,'Can add content type',4,'add_contenttype'),(14,'Can change content type',4,'change_contenttype'),(15,'Can delete content type',4,'delete_contenttype'),(16,'Can view content type',4,'view_contenttype'),(17,'Can add session',5,'add_session'),(18,'Can change session',5,'change_session'),(19,'Can delete session',5,'delete_session'),(20,'Can view session',5,'view_session'),(21,'Can add Rol',6,'add_rol'),(22,'Can change Rol',6,'change_rol'),(23,'Can delete Rol',6,'delete_rol'),(24,'Can view Rol',6,'view_rol'),(25,'Can add Usuario',7,'add_usuario'),(26,'Can change Usuario',7,'change_usuario'),(27,'Can delete Usuario',7,'delete_usuario'),(28,'Can view Usuario',7,'view_usuario'),(29,'Can add Producto',8,'add_producto'),(30,'Can change Producto',8,'change_producto'),(31,'Can delete Producto',8,'delete_producto'),(32,'Can view Producto',8,'view_producto'),(33,'Can add Punto de Venta',9,'add_puntoventa'),(34,'Can change Punto de Venta',9,'change_puntoventa'),(35,'Can delete Punto de Venta',9,'delete_puntoventa'),(36,'Can view Punto de Venta',9,'view_puntoventa'),(37,'Can add Menú',10,'add_menu'),(38,'Can change Menú',10,'change_menu'),(39,'Can delete Menú',10,'delete_menu'),(40,'Can view Menú',10,'view_menu'),(41,'Can add Ítem de Menú',11,'add_itemmenu'),(42,'Can change Ítem de Menú',11,'change_itemmenu'),(43,'Can delete Ítem de Menú',11,'delete_itemmenu'),(44,'Can view Ítem de Menú',11,'view_itemmenu'),(45,'Can add Jornada Diaria',12,'add_jornada'),(46,'Can change Jornada Diaria',12,'change_jornada'),(47,'Can delete Jornada Diaria',12,'delete_jornada'),(48,'Can view Jornada Diaria',12,'view_jornada'),(49,'Can add Movimiento de Caja',13,'add_movimientocaja'),(50,'Can change Movimiento de Caja',13,'change_movimientocaja'),(51,'Can delete Movimiento de Caja',13,'delete_movimientocaja'),(52,'Can view Movimiento de Caja',13,'view_movimientocaja'),(53,'Can add Caja Individual',14,'add_caja'),(54,'Can change Caja Individual',14,'change_caja'),(55,'Can delete Caja Individual',14,'delete_caja'),(56,'Can view Caja Individual',14,'view_caja'),(57,'Can add Descuento / Convenio',15,'add_descuento'),(58,'Can change Descuento / Convenio',15,'change_descuento'),(59,'Can delete Descuento / Convenio',15,'delete_descuento'),(60,'Can view Descuento / Convenio',15,'view_descuento'),(61,'Can add Venta',16,'add_venta'),(62,'Can change Venta',16,'change_venta'),(63,'Can delete Venta',16,'delete_venta'),(64,'Can view Venta',16,'view_venta'),(65,'Can add Detalle de Venta',17,'add_detalleventa'),(66,'Can change Detalle de Venta',17,'change_detalleventa'),(67,'Can delete Detalle de Venta',17,'delete_detalleventa'),(68,'Can view Detalle de Venta',17,'view_detalleventa'),(69,'Can add Pedido de Cocina',18,'add_pedido'),(70,'Can change Pedido de Cocina',18,'change_pedido'),(71,'Can delete Pedido de Cocina',18,'delete_pedido'),(72,'Can view Pedido de Cocina',18,'view_pedido'),(73,'Can add Asignación de Mesa',19,'add_asignacionmesa'),(74,'Can change Asignación de Mesa',19,'change_asignacionmesa'),(75,'Can delete Asignación de Mesa',19,'delete_asignacionmesa'),(76,'Can view Asignación de Mesa',19,'view_asignacionmesa'),(77,'Can add Mesa',20,'add_mesa'),(78,'Can change Mesa',20,'change_mesa'),(79,'Can delete Mesa',20,'delete_mesa'),(80,'Can view Mesa',20,'view_mesa'),(81,'Can add Comprobante',21,'add_comprobante'),(82,'Can change Comprobante',21,'change_comprobante'),(83,'Can delete Comprobante',21,'delete_comprobante'),(84,'Can view Comprobante',21,'view_comprobante'),(85,'Can add Registro de Auditoría',22,'add_registroauditoria'),(86,'Can change Registro de Auditoría',22,'change_registroauditoria'),(87,'Can delete Registro de Auditoría',22,'delete_registroauditoria'),(88,'Can view Registro de Auditoría',22,'view_registroauditoria');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `caja`
--

DROP TABLE IF EXISTS `caja`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `caja` (
  `id_caja` int NOT NULL AUTO_INCREMENT,
  `fecha_apertura` datetime(6) NOT NULL,
  `fecha_cierre` datetime(6) DEFAULT NULL,
  `monto_inicial` decimal(10,2) NOT NULL,
  `monto_final_esperado` decimal(10,2) NOT NULL,
  `monto_real` decimal(10,2) DEFAULT NULL,
  `diferencia` decimal(10,2) DEFAULT NULL,
  `estado` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `punto_venta_id` int NOT NULL,
  `usuario_id` int NOT NULL,
  `jornada_id` int NOT NULL,
  PRIMARY KEY (`id_caja`),
  KEY `caja_punto_venta_id_84b760b3_fk_punto_venta_id_punto_venta` (`punto_venta_id`),
  KEY `caja_usuario_id_73ec6cff_fk_usuario_id_usuario` (`usuario_id`),
  KEY `caja_jornada_id_d6de3505_fk_jornada_id_jornada` (`jornada_id`),
  CONSTRAINT `caja_jornada_id_d6de3505_fk_jornada_id_jornada` FOREIGN KEY (`jornada_id`) REFERENCES `jornada` (`id_jornada`),
  CONSTRAINT `caja_punto_venta_id_84b760b3_fk_punto_venta_id_punto_venta` FOREIGN KEY (`punto_venta_id`) REFERENCES `punto_venta` (`id_punto_venta`),
  CONSTRAINT `caja_usuario_id_73ec6cff_fk_usuario_id_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `caja`
--

LOCK TABLES `caja` WRITE;
/*!40000 ALTER TABLE `caja` DISABLE KEYS */;
INSERT INTO `caja` VALUES (1,'2026-11-20 17:14:27.179918','2026-11-25 14:00:04.995468',50000.00,84970.00,84970.00,0.00,'CERRADA',1,2,2),(2,'2026-11-22 14:41:03.233705','2026-11-25 14:00:04.995468',50000.00,50000.00,50000.00,0.00,'CERRADA',2,2,1),(3,'2026-11-25 14:00:05.042469','2026-11-25 14:00:04.995468',50000.00,71000.00,71000.00,0.00,'CERRADA',1,2,3),(4,'2026-11-25 14:00:05.048473','2026-11-25 14:00:04.995468',30000.00,43500.00,43500.00,0.00,'CERRADA',2,5,4),(5,'2026-11-25 14:00:05.052468','2026-11-25 14:00:04.995468',30000.00,67980.00,67980.00,0.00,'CERRADA',3,6,5);
/*!40000 ALTER TABLE `caja` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `comprobante`
--

DROP TABLE IF EXISTS `comprobante`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `comprobante` (
  `id_comprobante` int NOT NULL AUTO_INCREMENT,
  `tipo_comprobante` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `folio` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `fecha_emision` datetime(6) NOT NULL,
  `cantidad_impresiones` int unsigned NOT NULL,
  `contenido_original` json NOT NULL,
  `pedido_id` int DEFAULT NULL,
  `venta_id` int NOT NULL,
  PRIMARY KEY (`id_comprobante`),
  UNIQUE KEY `folio` (`folio`),
  KEY `comprobante_pedido_id_9bac6736_fk_pedido_id_pedido` (`pedido_id`),
  KEY `comprobante_venta_id_54fa1097_fk_venta_id_venta` (`venta_id`),
  CONSTRAINT `comprobante_pedido_id_9bac6736_fk_pedido_id_pedido` FOREIGN KEY (`pedido_id`) REFERENCES `pedido` (`id_pedido`),
  CONSTRAINT `comprobante_venta_id_54fa1097_fk_venta_id_venta` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`id_venta`),
  CONSTRAINT `comprobante_chk_1` CHECK ((`cantidad_impresiones` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=30 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `comprobante`
--

LOCK TABLES `comprobante` WRITE;
/*!40000 ALTER TABLE `comprobante` DISABLE KEYS */;
INSERT INTO `comprobante` VALUES (1,'BOLETA_INTERNA','A00001','2026-11-20 17:18:45.878090',1,'{\"cp\": \"CP 28200\", \"folio\": \"A00001\", \"orden\": \"Mesa E3\", \"total\": 9990.0, \"cajero\": \"CARLOS MUÑOZ (CAJA)\", \"comuna\": \"RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS\", \"empresa\": \"SAFARI ADVENTURE\", \"rut_rfc\": \"RFC: 76.041.631-2\", \"detalles\": [{\"tipo\": \"ELABORACION_PROPIA\", \"cantidad\": 1, \"producto\": \"Sándwich Mechada Italiana\", \"subtotal\": 7990.0, \"observacion\": \"\", \"precio_unitario\": 7990.0}, {\"tipo\": \"TERMINADO\", \"cantidad\": 1, \"producto\": \"Bebida en Lata 350cc\", \"subtotal\": 2000.0, \"observacion\": \"\", \"precio_unitario\": 2000.0}], \"direccion\": \"CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)\", \"fecha_hora\": \"20/11/2026 05:18:45 PM\", \"medio_pago\": \"EFECTIVO\", \"punto_venta\": \"Restaurante Principal\", \"razon_social\": \"SAFARI ADVENTURE SAC\", \"trabajador_consumidor\": null}',1,1),(2,'COCINA','COC-A00001','2026-11-20 17:18:45.880096',1,'{\"folio\": \"COC-A00001\", \"items\": [{\"cantidad\": 1, \"producto\": \"Sándwich Mechada Italiana\", \"observacion\": \"\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Mesa E3\", \"fecha_hora\": \"20/11/2026 05:18:45 PM\", \"tipo_ticket\": \"COMANDA DE COCINA\"}',1,1),(3,'PEDIDO_PAGADO','BAR-A00001','2026-11-20 17:18:45.882094',1,'{\"folio\": \"BAR-A00001\", \"items\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 1, \"producto\": \"Bebida en Lata 350cc\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Mesa E3\", \"fecha_hora\": \"20/11/2026 05:18:45 PM\", \"tipo_ticket\": \"TICKET RETIRO EN BARRA\"}',1,1),(4,'BOLETA_INTERNA','A00002','2026-11-20 17:19:39.421310',1,'{\"cp\": \"CP 28200\", \"folio\": \"A00002\", \"orden\": \"Mesa A1\", \"total\": 14990.0, \"cajero\": \"CARLOS MUÑOZ (CAJA)\", \"comuna\": \"RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS\", \"empresa\": \"SAFARI ADVENTURE\", \"rut_rfc\": \"RFC: 76.041.631-2\", \"detalles\": [{\"tipo\": \"ELABORACION_PROPIA\", \"cantidad\": 1, \"producto\": \"Pizza Familiar Selvática\", \"subtotal\": 12990.0, \"observacion\": \"Para llevar\", \"precio_unitario\": 12990.0}, {\"tipo\": \"TERMINADO\", \"cantidad\": 1, \"producto\": \"Bebida en Lata 350cc\", \"subtotal\": 2000.0, \"observacion\": \"\", \"precio_unitario\": 2000.0}], \"direccion\": \"CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)\", \"fecha_hora\": \"20/11/2026 05:19:39 PM\", \"medio_pago\": \"EFECTIVO\", \"punto_venta\": \"Restaurante Principal\", \"razon_social\": \"SAFARI ADVENTURE SAC\", \"trabajador_consumidor\": null}',2,2),(5,'COCINA','COC-A00002','2026-11-20 17:19:39.423285',1,'{\"folio\": \"COC-A00002\", \"items\": [{\"cantidad\": 1, \"producto\": \"Pizza Familiar Selvática\", \"observacion\": \"Para llevar\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Mesa A1\", \"fecha_hora\": \"20/11/2026 05:19:39 PM\", \"tipo_ticket\": \"COMANDA DE COCINA\"}',2,2),(6,'PEDIDO_PAGADO','BAR-A00002','2026-11-20 17:19:39.428295',1,'{\"folio\": \"BAR-A00002\", \"items\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 1, \"producto\": \"Bebida en Lata 350cc\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Mesa A1\", \"fecha_hora\": \"20/11/2026 05:19:39 PM\", \"tipo_ticket\": \"TICKET RETIRO EN BARRA\"}',2,2),(7,'BOLETA_INTERNA','A00003','2026-11-20 17:22:53.111903',1,'{\"cp\": \"CP 28200\", \"folio\": \"A00003\", \"orden\": \"Barra / Retiro\", \"total\": 9990.0, \"cajero\": \"CARLOS MUÑOZ (CAJA)\", \"comuna\": \"RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS\", \"empresa\": \"SAFARI ADVENTURE\", \"rut_rfc\": \"RFC: 76.041.631-2\", \"detalles\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 1, \"producto\": \"Bebida en Lata 350cc\", \"subtotal\": 2000.0, \"observacion\": \"\", \"precio_unitario\": 2000.0}, {\"tipo\": \"ELABORACION_PROPIA\", \"cantidad\": 1, \"producto\": \"Sándwich Mechada Italiana\", \"subtotal\": 7990.0, \"observacion\": \"Sin mayonesa\", \"precio_unitario\": 7990.0}], \"direccion\": \"CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)\", \"fecha_hora\": \"20/11/2026 05:22:53 PM\", \"medio_pago\": \"EFECTIVO\", \"punto_venta\": \"Restaurante Principal\", \"razon_social\": \"SAFARI ADVENTURE SAC\", \"trabajador_consumidor\": null}',3,3),(8,'COCINA','COC-A00003','2026-11-20 17:22:53.112905',1,'{\"folio\": \"COC-A00003\", \"items\": [{\"cantidad\": 1, \"producto\": \"Sándwich Mechada Italiana\", \"observacion\": \"Sin mayonesa\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Barra / Retiro\", \"fecha_hora\": \"20/11/2026 05:22:53 PM\", \"tipo_ticket\": \"COMANDA DE COCINA\"}',3,3),(9,'PEDIDO_PAGADO','BAR-A00003','2026-11-20 17:22:53.114904',1,'{\"folio\": \"BAR-A00003\", \"items\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 1, \"producto\": \"Bebida en Lata 350cc\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Barra / Retiro\", \"fecha_hora\": \"20/11/2026 05:22:53 PM\", \"tipo_ticket\": \"TICKET RETIRO EN BARRA\"}',3,3),(10,'BOLETA_INTERNA','A00005','2026-11-25 14:00:05.083470',1,'{\"cp\": \"CP 28200\", \"folio\": \"A00005\", \"orden\": \"Mesa A1\", \"total\": 21000.0, \"cajero\": \"CARLOS MUÑOZ (RESTAURANTE)\", \"comuna\": \"RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS\", \"empresa\": \"SAFARI ADVENTURE\", \"rut_rfc\": \"RFC: 76.041.631-2\", \"detalles\": [{\"tipo\": \"ELABORACION_PROPIA\", \"cantidad\": 2, \"producto\": \"Hamburguesa Safari Angus\", \"subtotal\": 17000.0, \"observacion\": \"Sin cebolla\", \"precio_unitario\": 8500.0}, {\"tipo\": \"TERMINADO\", \"cantidad\": 2, \"producto\": \"Bebida en Lata 350cc\", \"subtotal\": 4000.0, \"observacion\": \"\", \"precio_unitario\": 2000.0}], \"descuento\": 0.0, \"direccion\": \"CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"medio_pago\": \"EFECTIVO\", \"punto_venta\": \"Restaurante Principal\", \"razon_social\": \"SAFARI ADVENTURE SAC\", \"trabajador_consumidor\": null}',4,5),(11,'COCINA','COC-A00005','2026-11-25 14:00:05.091471',1,'{\"folio\": \"COC-A00005\", \"items\": [{\"cantidad\": 2, \"producto\": \"Hamburguesa Safari Angus\", \"observacion\": \"Sin cebolla\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Mesa A1\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"tipo_ticket\": \"COMANDA DE COCINA\"}',4,5),(12,'PEDIDO_PAGADO','BAR-A00005','2026-11-25 14:00:05.093471',1,'{\"folio\": \"BAR-A00005\", \"items\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 2, \"producto\": \"Bebida en Lata 350cc\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Mesa A1\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"tipo_ticket\": \"TICKET RETIRO EN BARRA\"}',4,5),(13,'BOLETA_INTERNA','A00006','2026-11-25 14:00:05.108467',1,'{\"cp\": \"CP 28200\", \"folio\": \"A00006\", \"orden\": \"Mesa B2\", \"total\": 21390.0, \"cajero\": \"CARLOS MUÑOZ (RESTAURANTE)\", \"comuna\": \"RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS\", \"empresa\": \"SAFARI ADVENTURE\", \"rut_rfc\": \"RFC: 76.041.631-2\", \"detalles\": [{\"tipo\": \"ELABORACION_PROPIA\", \"cantidad\": 1, \"producto\": \"Pizza Familiar Selvática\", \"subtotal\": 12990.0, \"observacion\": \"Bien cocida\", \"precio_unitario\": 12990.0}, {\"tipo\": \"TERMINADO\", \"cantidad\": 3, \"producto\": \"Jugo Natural 400cc\", \"subtotal\": 8400.0, \"observacion\": \"\", \"precio_unitario\": 2800.0}], \"descuento\": 0.0, \"direccion\": \"CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"medio_pago\": \"TARJETA DE DÉBITO\", \"punto_venta\": \"Restaurante Principal\", \"razon_social\": \"SAFARI ADVENTURE SAC\", \"trabajador_consumidor\": null}',5,6),(14,'COCINA','COC-A00006','2026-11-25 14:00:05.110469',1,'{\"folio\": \"COC-A00006\", \"items\": [{\"cantidad\": 1, \"producto\": \"Pizza Familiar Selvática\", \"observacion\": \"Bien cocida\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Mesa B2\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"tipo_ticket\": \"COMANDA DE COCINA\"}',5,6),(15,'PEDIDO_PAGADO','BAR-A00006','2026-11-25 14:00:05.111471',1,'{\"folio\": \"BAR-A00006\", \"items\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 3, \"producto\": \"Jugo Natural 400cc\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Mesa B2\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"tipo_ticket\": \"TICKET RETIRO EN BARRA\"}',5,6),(16,'BOLETA_INTERNA','A00007','2026-11-25 14:00:05.123469',1,'{\"cp\": \"CP 28200\", \"folio\": \"A00007\", \"orden\": \"Barra / Retiro\", \"total\": 16800.0, \"cajero\": \"CARLOS MUÑOZ (RESTAURANTE)\", \"comuna\": \"RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS\", \"empresa\": \"SAFARI ADVENTURE\", \"rut_rfc\": \"RFC: 76.041.631-2\", \"detalles\": [{\"tipo\": \"ELABORACION_PROPIA\", \"cantidad\": 2, \"producto\": \"Completo Italiano Safari\", \"subtotal\": 5600.0, \"observacion\": \"Sin mayonesa\", \"precio_unitario\": 2800.0}, {\"tipo\": \"TICKET_ACTIVIDAD\", \"cantidad\": 2, \"producto\": \"Ticket Tirolesa Safari\", \"subtotal\": 11200.0, \"observacion\": \"\", \"precio_unitario\": 5600.0}], \"descuento\": 4200.0, \"direccion\": \"CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"medio_pago\": \"TRANSFERENCIA BANCARIA\", \"punto_venta\": \"Restaurante Principal\", \"razon_social\": \"SAFARI ADVENTURE SAC\", \"trabajador_consumidor\": null}',6,7),(17,'COCINA','COC-A00007','2026-11-25 14:00:05.125469',1,'{\"folio\": \"COC-A00007\", \"items\": [{\"cantidad\": 2, \"producto\": \"Completo Italiano Safari\", \"observacion\": \"Sin mayonesa\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Barra / Retiro\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"tipo_ticket\": \"COMANDA DE COCINA\"}',6,7),(18,'PEDIDO_PAGADO','BAR-A00007','2026-11-25 14:00:05.127472',1,'{\"folio\": \"BAR-A00007\", \"items\": [{\"tipo\": \"TICKET_ACTIVIDAD\", \"cantidad\": 2, \"producto\": \"Ticket Tirolesa Safari\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Barra / Retiro\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"tipo_ticket\": \"TICKET RETIRO EN BARRA\"}',6,7),(19,'BOLETA_INTERNA','A00008','2026-11-25 14:00:05.139470',1,'{\"cp\": \"CP 28200\", \"folio\": \"A00008\", \"orden\": \"Barra / Retiro\", \"total\": 9190.0, \"cajero\": \"CARLOS MUÑOZ (RESTAURANTE)\", \"comuna\": \"RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS\", \"empresa\": \"SAFARI ADVENTURE\", \"rut_rfc\": \"RFC: 76.041.631-2\", \"detalles\": [{\"tipo\": \"ELABORACION_PROPIA\", \"cantidad\": 1, \"producto\": \"Churrasco Italiano\", \"subtotal\": 6990.0, \"observacion\": \"Colación turno\", \"precio_unitario\": 6990.0}, {\"tipo\": \"TERMINADO\", \"cantidad\": 1, \"producto\": \"Café Espresso / Americano\", \"subtotal\": 2200.0, \"observacion\": \"\", \"precio_unitario\": 2200.0}], \"descuento\": 0.0, \"direccion\": \"CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"medio_pago\": \"CONSUMO INTERNO AUTORIZADO\", \"punto_venta\": \"Restaurante Principal\", \"razon_social\": \"SAFARI ADVENTURE SAC\", \"trabajador_consumidor\": \"Gonzalo Morales (Cocina)\"}',7,8),(20,'COCINA','COC-A00008','2026-11-25 14:00:05.140471',1,'{\"folio\": \"COC-A00008\", \"items\": [{\"cantidad\": 1, \"producto\": \"Churrasco Italiano\", \"observacion\": \"Colación turno\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Barra / Retiro\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"tipo_ticket\": \"COMANDA DE COCINA\"}',7,8),(21,'PEDIDO_PAGADO','BAR-A00008','2026-11-25 14:00:05.142472',1,'{\"folio\": \"BAR-A00008\", \"items\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 1, \"producto\": \"Café Espresso / Americano\"}], \"cajero\": \"cajero1\", \"ubicacion\": \"Barra / Retiro\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"tipo_ticket\": \"TICKET RETIRO EN BARRA\"}',7,8),(22,'BOLETA_INTERNA','A00009','2026-11-25 14:00:05.152469',1,'{\"cp\": \"CP 28200\", \"folio\": \"A00009\", \"orden\": \"Barra / Retiro\", \"total\": 13500.0, \"cajero\": \"VALERIA ROJAS (HELADERÍA)\", \"comuna\": \"RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS\", \"empresa\": \"SAFARI ADVENTURE\", \"rut_rfc\": \"RFC: 76.041.631-2\", \"detalles\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 3, \"producto\": \"Helado Artesanal Doble\", \"subtotal\": 10500.0, \"observacion\": \"\", \"precio_unitario\": 3500.0}, {\"tipo\": \"TERMINADO\", \"cantidad\": 2, \"producto\": \"Agua Mineral 500cc\", \"subtotal\": 3000.0, \"observacion\": \"\", \"precio_unitario\": 1500.0}], \"descuento\": 0.0, \"direccion\": \"CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"medio_pago\": \"EFECTIVO\", \"punto_venta\": \"Heladería Safari\", \"razon_social\": \"SAFARI ADVENTURE SAC\", \"trabajador_consumidor\": null}',NULL,9),(23,'PEDIDO_PAGADO','BAR-A00009','2026-11-25 14:00:05.155173',1,'{\"folio\": \"BAR-A00009\", \"items\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 3, \"producto\": \"Helado Artesanal Doble\"}, {\"tipo\": \"TERMINADO\", \"cantidad\": 2, \"producto\": \"Agua Mineral 500cc\"}], \"cajero\": \"cajero2\", \"ubicacion\": \"Barra / Retiro\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"tipo_ticket\": \"TICKET RETIRO EN BARRA\"}',NULL,9),(24,'BOLETA_INTERNA','A00010','2026-11-25 14:00:05.162192',1,'{\"cp\": \"CP 28200\", \"folio\": \"A00010\", \"orden\": \"Barra / Retiro\", \"total\": 13600.0, \"cajero\": \"VALERIA ROJAS (HELADERÍA)\", \"comuna\": \"RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS\", \"empresa\": \"SAFARI ADVENTURE\", \"rut_rfc\": \"RFC: 76.041.631-2\", \"detalles\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 4, \"producto\": \"Paleta Helada Safari\", \"subtotal\": 10000.0, \"observacion\": \"\", \"precio_unitario\": 2500.0}, {\"tipo\": \"TERMINADO\", \"cantidad\": 2, \"producto\": \"Snacks Papas Fritas\", \"subtotal\": 3600.0, \"observacion\": \"\", \"precio_unitario\": 1800.0}], \"descuento\": 0.0, \"direccion\": \"CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"medio_pago\": \"TARJETA DE CRÉDITO\", \"punto_venta\": \"Heladería Safari\", \"razon_social\": \"SAFARI ADVENTURE SAC\", \"trabajador_consumidor\": null}',NULL,10),(25,'PEDIDO_PAGADO','BAR-A00010','2026-11-25 14:00:05.164192',1,'{\"folio\": \"BAR-A00010\", \"items\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 4, \"producto\": \"Paleta Helada Safari\"}, {\"tipo\": \"TERMINADO\", \"cantidad\": 2, \"producto\": \"Snacks Papas Fritas\"}], \"cajero\": \"cajero2\", \"ubicacion\": \"Barra / Retiro\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"tipo_ticket\": \"TICKET RETIRO EN BARRA\"}',NULL,10),(26,'BOLETA_INTERNA','A00011','2026-11-25 14:00:05.173188',1,'{\"cp\": \"CP 28200\", \"folio\": \"A00011\", \"orden\": \"Barra / Retiro\", \"total\": 46970.0, \"cajero\": \"DIEGO FUENTES (SOUVENIRS)\", \"comuna\": \"RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS\", \"empresa\": \"SAFARI ADVENTURE\", \"rut_rfc\": \"RFC: 76.041.631-2\", \"detalles\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 1, \"producto\": \"Peluche León Safari\", \"subtotal\": 14990.0, \"observacion\": \"\", \"precio_unitario\": 14990.0}, {\"tipo\": \"TERMINADO\", \"cantidad\": 2, \"producto\": \"Llavero Jirafa Safari\", \"subtotal\": 7980.0, \"observacion\": \"\", \"precio_unitario\": 3990.0}, {\"tipo\": \"TICKET_ACTIVIDAD\", \"cantidad\": 2, \"producto\": \"Tour Safari Completo\", \"subtotal\": 24000.0, \"observacion\": \"\", \"precio_unitario\": 12000.0}], \"descuento\": 0.0, \"direccion\": \"CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"medio_pago\": \"TARJETA DE DÉBITO\", \"punto_venta\": \"Punto Peluches & Souvenirs\", \"razon_social\": \"SAFARI ADVENTURE SAC\", \"trabajador_consumidor\": null}',NULL,11),(27,'PEDIDO_PAGADO','BAR-A00011','2026-11-25 14:00:05.174193',1,'{\"folio\": \"BAR-A00011\", \"items\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 1, \"producto\": \"Peluche León Safari\"}, {\"tipo\": \"TERMINADO\", \"cantidad\": 2, \"producto\": \"Llavero Jirafa Safari\"}, {\"tipo\": \"TICKET_ACTIVIDAD\", \"cantidad\": 2, \"producto\": \"Tour Safari Completo\"}], \"cajero\": \"cajero3\", \"ubicacion\": \"Barra / Retiro\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"tipo_ticket\": \"TICKET RETIRO EN BARRA\"}',NULL,11),(28,'BOLETA_INTERNA','A00012','2026-11-25 14:00:05.187188',1,'{\"cp\": \"CP 28200\", \"folio\": \"A00012\", \"orden\": \"Barra / Retiro\", \"total\": 37980.0, \"cajero\": \"DIEGO FUENTES (SOUVENIRS)\", \"comuna\": \"RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS\", \"empresa\": \"SAFARI ADVENTURE\", \"rut_rfc\": \"RFC: 76.041.631-2\", \"detalles\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 2, \"producto\": \"Gorro Explorador Safari\", \"subtotal\": 19980.0, \"observacion\": \"\", \"precio_unitario\": 9990.0}, {\"tipo\": \"TICKET_ACTIVIDAD\", \"cantidad\": 3, \"producto\": \"Ticket Safari Grandes Felinos\", \"subtotal\": 18000.0, \"observacion\": \"\", \"precio_unitario\": 6000.0}], \"descuento\": 0.0, \"direccion\": \"CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"medio_pago\": \"EFECTIVO\", \"punto_venta\": \"Punto Peluches & Souvenirs\", \"razon_social\": \"SAFARI ADVENTURE SAC\", \"trabajador_consumidor\": null}',NULL,12),(29,'PEDIDO_PAGADO','BAR-A00012','2026-11-25 14:00:05.188190',1,'{\"folio\": \"BAR-A00012\", \"items\": [{\"tipo\": \"TERMINADO\", \"cantidad\": 2, \"producto\": \"Gorro Explorador Safari\"}, {\"tipo\": \"TICKET_ACTIVIDAD\", \"cantidad\": 3, \"producto\": \"Ticket Safari Grandes Felinos\"}], \"cajero\": \"cajero3\", \"ubicacion\": \"Barra / Retiro\", \"fecha_hora\": \"25/11/2026 02:00:04 PM\", \"tipo_ticket\": \"TICKET RETIRO EN BARRA\"}',NULL,12);
/*!40000 ALTER TABLE `comprobante` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `descuento`
--

DROP TABLE IF EXISTS `descuento`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `descuento` (
  `id_descuento` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `porcentaje` decimal(5,2) NOT NULL,
  `activo` tinyint(1) NOT NULL,
  PRIMARY KEY (`id_descuento`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `descuento`
--

LOCK TABLES `descuento` WRITE;
/*!40000 ALTER TABLE `descuento` DISABLE KEYS */;
/*!40000 ALTER TABLE `descuento` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `detalle_venta`
--

DROP TABLE IF EXISTS `detalle_venta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `detalle_venta` (
  `id_detalle_venta` int NOT NULL AUTO_INCREMENT,
  `cantidad` int unsigned NOT NULL,
  `precio_original` decimal(10,2) NOT NULL,
  `precio_aplicado` decimal(10,2) NOT NULL,
  `subtotal` decimal(10,2) NOT NULL,
  `observacion` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `descuento_id` int DEFAULT NULL,
  `producto_id` int NOT NULL,
  `venta_id` int NOT NULL,
  PRIMARY KEY (`id_detalle_venta`),
  KEY `detalle_venta_descuento_id_3d54c4cc_fk_descuento_id_descuento` (`descuento_id`),
  KEY `detalle_venta_producto_id_d6b1f3f3_fk_producto_id_producto` (`producto_id`),
  KEY `detalle_venta_venta_id_ecf1a1a3_fk_venta_id_venta` (`venta_id`),
  CONSTRAINT `detalle_venta_descuento_id_3d54c4cc_fk_descuento_id_descuento` FOREIGN KEY (`descuento_id`) REFERENCES `descuento` (`id_descuento`),
  CONSTRAINT `detalle_venta_producto_id_d6b1f3f3_fk_producto_id_producto` FOREIGN KEY (`producto_id`) REFERENCES `producto` (`id_producto`),
  CONSTRAINT `detalle_venta_venta_id_ecf1a1a3_fk_venta_id_venta` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`id_venta`),
  CONSTRAINT `detalle_venta_chk_1` CHECK ((`cantidad` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=25 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `detalle_venta`
--

LOCK TABLES `detalle_venta` WRITE;
/*!40000 ALTER TABLE `detalle_venta` DISABLE KEYS */;
INSERT INTO `detalle_venta` VALUES (1,1,7990.00,7990.00,7990.00,NULL,NULL,3,1),(2,1,2000.00,2000.00,2000.00,NULL,NULL,6,1),(3,1,12990.00,12990.00,12990.00,'Para llevar',NULL,2,2),(4,1,2000.00,2000.00,2000.00,NULL,NULL,6,2),(5,1,2000.00,2000.00,2000.00,NULL,NULL,6,3),(6,1,7990.00,7990.00,7990.00,'Sin mayonesa',NULL,3,3),(7,1,1500.00,1500.00,1500.00,'Colación turno tarde personal',NULL,7,4),(8,2,8500.00,8500.00,17000.00,'Sin cebolla',NULL,1,5),(9,2,2000.00,2000.00,4000.00,NULL,NULL,6,5),(10,1,12990.00,12990.00,12990.00,'Bien cocida',NULL,2,6),(11,3,2800.00,2800.00,8400.00,NULL,NULL,8,6),(12,2,3500.00,2800.00,5600.00,'Sin mayonesa',NULL,14,7),(13,2,7000.00,5600.00,11200.00,NULL,NULL,22,7),(14,1,6990.00,6990.00,6990.00,'Colación turno',NULL,15,8),(15,1,2200.00,2200.00,2200.00,NULL,NULL,9,8),(16,3,3500.00,3500.00,10500.00,NULL,NULL,10,9),(17,2,1500.00,1500.00,3000.00,NULL,NULL,7,9),(18,4,2500.00,2500.00,10000.00,NULL,NULL,17,10),(19,2,1800.00,1800.00,3600.00,NULL,NULL,18,10),(20,1,14990.00,14990.00,14990.00,NULL,NULL,19,11),(21,2,3990.00,3990.00,7980.00,NULL,NULL,20,11),(22,2,12000.00,12000.00,24000.00,NULL,NULL,13,11),(23,2,9990.00,9990.00,19980.00,NULL,NULL,21,12),(24,3,6000.00,6000.00,18000.00,NULL,NULL,11,12);
/*!40000 ALTER TABLE `detalle_venta` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext COLLATE utf8mb4_unicode_ci,
  `object_repr` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_usuario_id_usuario` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_usuario_id_usuario` FOREIGN KEY (`user_id`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_admin_log`
--

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `model` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES (1,'admin','logentry'),(22,'auditoria','registroauditoria'),(3,'auth','group'),(2,'auth','permission'),(14,'caja','caja'),(12,'caja','jornada'),(13,'caja','movimientocaja'),(11,'catalogo','itemmenu'),(10,'catalogo','menu'),(8,'catalogo','producto'),(9,'catalogo','puntoventa'),(18,'cocina','pedido'),(21,'comprobantes','comprobante'),(4,'contenttypes','contenttype'),(19,'mesas','asignacionmesa'),(20,'mesas','mesa'),(5,'sessions','session'),(6,'usuarios','rol'),(7,'usuarios','usuario'),(15,'ventas','descuento'),(17,'ventas','detalleventa'),(16,'ventas','venta');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=33 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES (1,'catalogo','0001_initial','2026-11-20 00:27:45.823116'),(2,'contenttypes','0001_initial','2026-11-20 00:27:45.883528'),(3,'contenttypes','0002_remove_content_type_name','2026-11-20 00:27:46.036472'),(4,'auth','0001_initial','2026-11-20 00:27:46.489657'),(5,'auth','0002_alter_permission_name_max_length','2026-11-20 00:27:46.578898'),(6,'auth','0003_alter_user_email_max_length','2026-11-20 00:27:46.587311'),(7,'auth','0004_alter_user_username_opts','2026-11-20 00:27:46.595514'),(8,'auth','0005_alter_user_last_login_null','2026-11-20 00:27:46.603884'),(9,'auth','0006_require_contenttypes_0002','2026-11-20 00:27:46.606072'),(10,'auth','0007_alter_validators_add_error_messages','2026-11-20 00:27:46.614065'),(11,'auth','0008_alter_user_username_max_length','2026-11-20 00:27:46.621581'),(12,'auth','0009_alter_user_last_name_max_length','2026-11-20 00:27:46.629581'),(13,'auth','0010_alter_group_name_max_length','2026-11-20 00:27:46.649639'),(14,'auth','0011_update_proxy_permissions','2026-11-20 00:27:46.669229'),(15,'auth','0012_alter_user_first_name_max_length','2026-11-20 00:27:46.677701'),(16,'usuarios','0001_initial','2026-11-20 00:27:47.444897'),(17,'admin','0001_initial','2026-11-20 00:27:47.668541'),(18,'admin','0002_logentry_remove_auto_add','2026-11-20 00:27:47.682878'),(19,'admin','0003_logentry_add_action_flag_choices','2026-11-20 00:27:47.696715'),(20,'auditoria','0001_initial','2026-11-20 00:27:47.725159'),(21,'auditoria','0002_initial','2026-11-20 00:27:47.824859'),(22,'caja','0001_initial','2026-11-20 00:27:48.023005'),(23,'caja','0002_initial','2026-11-20 00:27:48.825511'),(24,'ventas','0001_initial','2026-11-20 00:27:49.458630'),(25,'cocina','0001_initial','2026-11-20 00:27:49.486233'),(26,'cocina','0002_initial','2026-11-20 00:27:49.634113'),(27,'comprobantes','0001_initial','2026-11-20 00:27:49.808251'),(28,'comprobantes','0002_initial','2026-11-20 00:27:49.922292'),(29,'mesas','0001_initial','2026-11-20 00:27:49.973991'),(30,'mesas','0002_initial','2026-11-20 00:27:50.616445'),(31,'sessions','0001_initial','2026-11-20 00:27:50.748717'),(32,'mesas','0003_mesa_mesa_principal','2026-11-25 16:25:20.508085');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `session_data` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_session`
--

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
INSERT INTO `django_session` VALUES ('1hdpneeghezo4fskh0to4orsvdff5ugq','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV8lS:7k5p-Osyb0fPXfynUarW66kUr1SneXAcjzqfQRht07E','2026-12-06 14:41:58.920229'),('1o11fp23y6d1x862bybwfkhyfm9i91u2','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xUSAu:EslBWXEe3jUvo9ZTVk3vhtoiGRzFDu2fChwA-hajaaw','2026-12-04 17:13:24.695301'),('20284cr8mbj55ti65dmygl7z4qy1oinh','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8ny:1PaBpWN07Ktte63Tdduepyu0saclkVcMTwRrIh-ui0Q','2026-12-06 14:44:34.690812'),('2hex32i7ceic6vo9915pylp8f9p9xauy','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV8kt:u00dWWnzhLWFBau4jLtJQPFn_CPNGeHILr9cRFi1oGg','2026-12-06 14:41:23.336975'),('2obiy7v1e4nnp02ay4pv4127yj6wvtdj','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lR:33A-UwEWX0Bb3dt1bJmaWWDR1QeZ1HgIYPkovzB7fdQ','2026-12-06 14:41:57.784576'),('2t9dyhdcxgak38kxlxtbzoj1v09gpb11','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lR:33A-UwEWX0Bb3dt1bJmaWWDR1QeZ1HgIYPkovzB7fdQ','2026-12-06 14:41:57.731381'),('2yc2jfx9wrbf8t4f4780uk4rt26bbcyl','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8oN:CI_lYQvLYIx1j5urCpvlZUjG0piFSM_HBGLRpojbngk','2026-12-06 14:44:59.234466'),('3k6oxk5iuashxuv8jhbu8f4r1dktjti5','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV8oF:rSXGgnhHIc0XhokNvS-lGKp8Ha7EU6altLumYkkW-zA','2026-12-06 14:44:51.292986'),('3mbz2z8gn6ijkczgox3p5onctb07zxhf','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lS:uLSmayK4Gvc2Ak2AT0n-ZLl9prpTvYTxi74DsbasCfA','2026-12-06 14:41:58.604068'),('3vg8tx5q6wohzlbt8a3507gmeejz3v7p','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8kp:JA6bHNIY92TQrPCv48KQUXIBldiMQrzdlKGeRuct-14','2026-12-06 14:41:19.910860'),('3x9rmnhqu7712c4y8g37dab4wcve841s','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lR:33A-UwEWX0Bb3dt1bJmaWWDR1QeZ1HgIYPkovzB7fdQ','2026-12-06 14:41:57.596934'),('64sv9lgeuy3eeqzu17l1teyvvpsdx620','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xUSKn:i-gaBlVisOHj9Wb8njq7jznE_KzMPdobUISHUiBRSqw','2026-12-04 17:23:37.367555'),('69rpsyunv32teu5jffstjv9z426l5tmg','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV8lS:7k5p-Osyb0fPXfynUarW66kUr1SneXAcjzqfQRht07E','2026-12-06 14:41:58.952726'),('6a0xlil82i9pvqmscnx2707uk22bh9pi','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV9Vt:PQuaryG6z5rSRneVM-e4TWBJ8tMVv_FKQ3FU-paBw4A','2026-12-06 15:29:57.402706'),('6aq55qz4sp19uqw7ii0s4xrjtv4xmmg7','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xUSHs:zgVOfGWfrG81oVx5XNZk6mmZJIVFfuvYFNlOcBTJmb8','2026-12-04 17:20:36.189259'),('6g6otsr8dhme8ehlj7ikxsptxmfc4iuq','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV8lS:7k5p-Osyb0fPXfynUarW66kUr1SneXAcjzqfQRht07E','2026-12-06 14:41:58.981703'),('78lzxmtfaxny9g2xgz525wunlxhyb0xr','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV9VH:0k7q5Y-KGmCk1O9Y7nm7KB5pb5JD2dZK4TgZVI8N4KY','2026-12-06 15:29:19.074738'),('7k6wazrti5semy5gu3ly77k6if1jg78j','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lS:uLSmayK4Gvc2Ak2AT0n-ZLl9prpTvYTxi74DsbasCfA','2026-12-06 14:41:58.612524'),('7w599e0i045pwlwby2psdtgvl2uw6531','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8om:g4tmJ6jeiQTJXsTLhWml0rlUHwYv740ONsowsVdPilc','2026-12-06 14:45:24.085464'),('7wsxci30e7sp20zkkwz8y0fusrusakbh','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8o7:7sflaHlNVkkFxtMhQGxFRBAv-QwkZlc5XjtQqRXxtUE','2026-12-06 14:44:43.365573'),('84276bts6r3bkihfsuetcvmnys1il3sy','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8oZ:SWdoCGWJXcSxN8N3yjgyNR7EpEK16bau2mOBBiALmwY','2026-12-06 14:45:11.995430'),('9eagygg4ct51j2ml3bgcr3mq4s20dbe0','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8l8:9qRR9kFv5TidolNKxeVbRQ-44wnBsoPT7euGdpI5t1g','2026-12-06 14:41:38.518225'),('9fmeme807w3v7iwu6md9kj80mecfwm8h','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8lC:3N6TTe1ogfRZWvFV1PE0DdFval9lJYDVakKf7_qL5Ow','2026-12-06 14:41:42.607100'),('a1qkvw9ftxr4xxgxx3t75vtta8my9d2e','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV8lS:7k5p-Osyb0fPXfynUarW66kUr1SneXAcjzqfQRht07E','2026-12-06 14:41:58.844458'),('a5ry1v58fvjbjj8c8b635tb09aqq9uhj','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV9WV:6pqKD-kP88i9cFmHMUiLbcXot8AZznwIUIkqLFxbtwQ','2026-12-06 15:30:35.664548'),('a9tqq24q6sp2z0a6gnq99yl8ejjl449d','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lS:uLSmayK4Gvc2Ak2AT0n-ZLl9prpTvYTxi74DsbasCfA','2026-12-06 14:41:58.614668'),('axg79aav3h6a2vx37e9qm5cgsw8igdv0','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV9W5:sXIxsyMk9J-y_XPQfZPpvYNO5Eo7gkAf2mc94ZoOFE8','2026-12-06 15:30:09.409967'),('b92gsrq10ft6jtxi0umzmxmsqzbwauqu','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8oB:pkis5PS90jbLarEXEs0RzTzOkOsLc_iWLRkotUmXmRY','2026-12-06 14:44:47.798108'),('bexxsvn9e2y99zmul7szhph8j4d6bgaw','.eJxVjMsOwiAQRf-FtSGF4TUu3fsNBBiQqoGktCvjv2uTLnR7zzn3xXzY1uq3kRc_EzszYKffLYb0yG0HdA_t1nnqbV3myHeFH3Twa6f8vBzu30ENo35rVUq0CSkioXRZaUfSglEkJFrAYAoAiExJOtCoLUzC2qAiGK2mUjR7fwDaAjcD:1xV8oI:lLbyzEdSU5iXo9bnDHXqegJgNd7pGmHHokfkXfYa8SE','2026-12-06 14:44:54.859445'),('c6hi0vi4cusdo59qj3rf9oa6zf9uv718','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV9W0:CppD53parnjj55fgfL1GSLlkWaG6uLhKZUjsGHJYkCI','2026-12-06 15:30:04.251799'),('cm4hn6toasxjegs5wul17mv68ygwjv9n','.eJxVjMsOwiAQRf-FtSGF4TUu3fsNBBiQqoGktCvjv2uTLnR7zzn3xXzY1uq3kRc_EzszYKffLYb0yG0HdA_t1nnqbV3myHeFH3Twa6f8vBzu30ENo35rVUq0CSkioXRZaUfSglEkJFrAYAoAiExJOtCoLUzC2qAiGK2mUjR7fwDaAjcD:1xV8kw:eEuUfdZz_bcNv8dgdwpIxFhJW4cHfWgws-6pKoovEVI','2026-12-06 14:41:26.872328'),('dhe8hedf2vdydendmywo88fhmfo7oy1c','.eJxVzM0OwiAQBOB34WwIy0LpevTeZyD8StXQpLQn47tLkx70OvPNvJl1-1bs3tJq58iuDNjlN_MuPFM9ivhw9b7wsNRtnT0_CD_bxqclptfttH8HxbXS1xlDNKNQGZPKoCgIk8iQARpokD6M4MELJCdJA1KHSuguvQaVJCL7fAHF8jaK:1xWFYr:HQfYG7eeNx7EPo6JZrtHPBGEKMtdTVxysPlOXysG0wM','2026-12-09 16:09:33.371725'),('ejsc03sjpk9mydrx2suk2fkzh468rccu','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV8lS:7k5p-Osyb0fPXfynUarW66kUr1SneXAcjzqfQRht07E','2026-12-06 14:41:58.864066'),('fo0dlv6saxwyidhf68n98b9va29hpc0n','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV9VN:R4mifk1egmo1Pq45f3WZFD3Grovyr3S3oAS7R6ONgdU','2026-12-06 15:29:25.022543'),('gxwe2vatcrwt1t8hvmqgz2n7qzkgo1cz','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV8lS:7k5p-Osyb0fPXfynUarW66kUr1SneXAcjzqfQRht07E','2026-12-06 14:41:58.960444'),('h2zy88sbd16lp1wlol22h7191652fr85','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8od:Li-Slvlx1c0shQ145aD_JMzWHkm_xC9n_7Za2RJUcEU','2026-12-06 14:45:15.793839'),('icc5m0tctfohxytenb34dxn7hkyle122','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lR:33A-UwEWX0Bb3dt1bJmaWWDR1QeZ1HgIYPkovzB7fdQ','2026-12-06 14:41:57.735763'),('iz9n5y37gkfe6o1oj9voif1l1iw9cebj','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV9Vc:ktf35lvB9b9VXa9ysYtxlNr6aYNC04eWJ9VfTlfTqj8','2026-12-06 15:29:40.918393'),('j3e2txjcz4cv12tayhhu5uwps43dbdeg','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV9WM:FrIq-LLiGT-d090QrjWEMFErxYrjv3QWExRnhoYAPNY','2026-12-06 15:30:26.080484'),('jmiakzuaax0mf347098o4p72tncxbgn2','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV8lS:7k5p-Osyb0fPXfynUarW66kUr1SneXAcjzqfQRht07E','2026-12-06 14:41:58.827499'),('js26vof6bi44pxdfksxbhux31a86tqax','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lS:uLSmayK4Gvc2Ak2AT0n-ZLl9prpTvYTxi74DsbasCfA','2026-12-06 14:41:58.593602'),('jwvkani2ny9bumm2oc6nqzon36b13j5u','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV8lS:7k5p-Osyb0fPXfynUarW66kUr1SneXAcjzqfQRht07E','2026-12-06 14:41:58.876075'),('k76j5txzt8uopbxi6dooe1molm68im7x','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lR:33A-UwEWX0Bb3dt1bJmaWWDR1QeZ1HgIYPkovzB7fdQ','2026-12-06 14:41:57.619174'),('kd63q214qav8i1zr7758k85ynzhuw2rf','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8ki:u1dWCrxMkc1hb8U_VbKOv71K8QywnwcH8lORRpejHnw','2026-12-06 14:41:12.644593'),('knf6ofrwxjr5jijkgvy4tgqkq2t8p7bx','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lO:CKgW-3LAQM_-Sr319L9ecw-pl2zlr2Jid0VX2gqC94s','2026-12-06 14:41:54.192538'),('kzgs8j4gn075ar1tkj5tkc3pxfhvfbpx','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8lH:awJcNNZ9KKdcgNoaDkybCFE_XEOqsM6wWkA6fNhE4Dk','2026-12-06 14:41:47.512071'),('l2jl81aj1swusz585abp204ibkt7kxe9','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lS:uLSmayK4Gvc2Ak2AT0n-ZLl9prpTvYTxi74DsbasCfA','2026-12-06 14:41:58.177486'),('lcpjlhh3qgxb0zmr2dqidvudvvlom38a','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV9WA:fH8OOwBDoNzvTvqh9muZQhQjju2KwpC3knIgsG8GUH0','2026-12-06 15:30:14.395649'),('lrbx52nyp7aegak32vkj4g4xoslleemv','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8l0:N_CrpJWP4p9HkpuUIGExCxr4zXuP-bhEhhdkwpR7ll4','2026-12-06 14:41:30.630271'),('n5jdbxqt9myjrz43bfnxn983rta0d51t','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8o2:oCAfoYZ_DqlbzHxn6q_5tFCAtdqwwcaICd0-M8wKZG8','2026-12-06 14:44:38.990781'),('nap81tgg92xhns9mi2daw5ohxbsksx5a','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8kd:P5SoYFhwDNivv3UqJ8i549Q6vMEjQATelM0ETjpBm54','2026-12-06 14:41:07.862005'),('nubhnvnjkglzsqa6it8rhlb203powmbn','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lR:33A-UwEWX0Bb3dt1bJmaWWDR1QeZ1HgIYPkovzB7fdQ','2026-12-06 14:41:57.651411'),('nwfhqs2dfm3dmucgddibfrhxg2cghs3d','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV9VX:zJvog4fDaEjI1GNcNx0-JHps6v5zIV1RYsyDDp2E824','2026-12-06 15:29:35.424903'),('og9ikk8rzte5j4t3y5xtph02z8qx800x','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lR:33A-UwEWX0Bb3dt1bJmaWWDR1QeZ1HgIYPkovzB7fdQ','2026-12-06 14:41:57.666679'),('oh1me6tey8ul08jm4ptbd8yzlfio403e','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8l4:8N2Vg3TrvUfzSICIG-6_gWHqa9hawfz_kmQZzNpigrs','2026-12-06 14:41:34.040932'),('oium70h7uv8wtjp437im5ec4qilz1tsg','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV8lS:7k5p-Osyb0fPXfynUarW66kUr1SneXAcjzqfQRht07E','2026-12-06 14:41:58.893552'),('qibtkfhh4ge03coltdsvs71r7hi06jua','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xUEKm:sbSPV2tHHqQSBvFpU2A1goOUoOWGd31mC7O7ju7F4_Q','2026-12-04 02:26:40.239713'),('r4krzgp1kf0dw8jscdbpfuau4yk80bzj','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8km:FpnX7Eh5sMzf3zeXmZmq73ulx9Or1x91uQCanmU_IKA','2026-12-06 14:41:16.309007'),('rdauo6sd817bpd1bdctveqe71aghwsgf','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV9VS:QcekCiO1Fpuw3of1u5-eHOE3dvOZ_lBSV1pXCtdqICk','2026-12-06 15:29:30.092409'),('rqslu6lt2ju7hv0g3nnlvbrj16hhndoc','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8lK:TiAJPsr2ut26MVvJzCJBLyvh-s_1TNMv3h0Q0ziO9Rw','2026-12-06 14:41:50.856686'),('su23h7kx7a2ct4z8yeqdv848h304o0e4','.eJxVjDkOwjAUBe_iGlk_eIsp6XMG6y8ODiBHipMKcXeIlALaNzPvpRJua0lby0uaRF2UVaffjZAfue5A7lhvs-a5rstEelf0QZseZsnP6-H-HRRs5VuDlw6ZA4Hrc2e8yfEMGAFZLEWKLgcSIXSC0AvwaBl5dB6MFTYhqvcHAJo44A:1xV8lS:7k5p-Osyb0fPXfynUarW66kUr1SneXAcjzqfQRht07E','2026-12-06 14:41:58.843443'),('sw2w9db6wjx857y2dn0uleqvlutao5ac','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV9WG:K3RMf5i5bdFaiu1jDUNdsueBWcFtmHWadL1El2T9cUc','2026-12-06 15:30:20.807308'),('uhffylut2rdtbjv6so7l7j71nr8wmzj6','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8oR:cD4dZp4b_sDzTjlijARdovD9WM3rSXrhFOOCZJyjNL4','2026-12-06 14:45:03.147178'),('v3p0f45tk2uo71ixyzqm2fithoa9tz9w','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV9Vo:XXf4d5cXLHqUE2iSS5Jrq-xwIdMWpduqwQjigfuK0AM','2026-12-06 15:29:52.389731'),('v3y0h8c2ax6jed02iyjumr7370n1icl6','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8kZ:I0DndL_Zc7woDKb-EI78iN1E_O2hIHUMCiuEvvWsf-E','2026-12-06 14:41:03.307661'),('v6lak9vunabx19n2v34t0dc1r1qqlsga','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lR:33A-UwEWX0Bb3dt1bJmaWWDR1QeZ1HgIYPkovzB7fdQ','2026-12-06 14:41:57.574936'),('vz132go4hjdpfzhn1ud566w9kqv3b1fv','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8oi:68H1RjoN415m4Ssp-xqSL6WTgiNeWq4gemfrj3uq1-M','2026-12-06 14:45:20.107203'),('whm3a8nr2qot2pwgn89c6c63wvkxytpg','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lR:33A-UwEWX0Bb3dt1bJmaWWDR1QeZ1HgIYPkovzB7fdQ','2026-12-06 14:41:57.585936'),('wiutaj8vtb7rilvmir9uiyuyvni2l994','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV8oV:mwNmuOjG26lo-eMVb2gNJOTT1lEDqhh7hVl9A3KhCmk','2026-12-06 14:45:07.473217'),('wkhjzfqzkn76uqozevzta2pizlut0qnj','.eJxVjMsOwiAQRf-FtSGF4TUu3fsNBBiQqoGktCvjv2uTLnR7zzn3xXzY1uq3kRc_EzszYKffLYb0yG0HdA_t1nnqbV3myHeFH3Twa6f8vBzu30ENo35rVUq0CSkioXRZaUfSglEkJFrAYAoAiExJOtCoLUzC2qAiGK2mUjR7fwDaAjcD:1xV9Vi:BKKuEZNQ26tU7hAot7njeAWDpBDDbEaUvzhLSA3HZmY','2026-12-06 15:29:46.278823'),('y4ku1pagaf830c5x1xnpwqgf160uw4y7','.eJxVjEsOwjAMBe-SNYraxI1Tluw5Q-XYDi2gROpnhbg7VOoCtm9m3ssMtK3jsC06D5OYs2nN6XdLxA8tO5A7lVu1XMs6T8nuij3oYq9V9Hk53L-DkZbxW3NEDs5zl8A3rqc2sPOoPmvTMwpA4xWpy1lYEFFS6wLGGIKnHgCSeX8A2GM3gA:1xV9WR:foeRcAbAe_LP-JIoJv8BCOeuD4Q9OlO520UqN4w5h58','2026-12-06 15:30:31.430235'),('yehj3qkahtgr5tktx3yecdw43wclzrf6','.eJxVjDsOwjAQBe_iGln-aS1T0nMGa9frxQEUS3FSIe4OkVJA-2bmvVTGbW15G3XJE6uzcur0uxGWR513wHecb12XPq_LRHpX9EGHvnauz8vh_h00HO1bi6tgMEog6wxAKETEsaQYxSeRGpjBAVBiMpwQ0UfDwdsiCS06p94fAxQ4uQ:1xV8lS:uLSmayK4Gvc2Ak2AT0n-ZLl9prpTvYTxi74DsbasCfA','2026-12-06 14:41:58.597608');
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `item_menu`
--

DROP TABLE IF EXISTS `item_menu`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `item_menu` (
  `id_item_menu` int NOT NULL AUTO_INCREMENT,
  `orden` int unsigned NOT NULL,
  `activo` tinyint(1) NOT NULL,
  `menu_id` int NOT NULL,
  `producto_id` int NOT NULL,
  PRIMARY KEY (`id_item_menu`),
  UNIQUE KEY `item_menu_menu_id_producto_id_04df77b0_uniq` (`menu_id`,`producto_id`),
  KEY `item_menu_producto_id_91860e26_fk_producto_id_producto` (`producto_id`),
  CONSTRAINT `item_menu_menu_id_308b70ff_fk_menu_id_menu` FOREIGN KEY (`menu_id`) REFERENCES `menu` (`id_menu`),
  CONSTRAINT `item_menu_producto_id_91860e26_fk_producto_id_producto` FOREIGN KEY (`producto_id`) REFERENCES `producto` (`id_producto`),
  CONSTRAINT `item_menu_chk_1` CHECK ((`orden` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=33 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `item_menu`
--

LOCK TABLES `item_menu` WRITE;
/*!40000 ALTER TABLE `item_menu` DISABLE KEYS */;
INSERT INTO `item_menu` VALUES (1,1,1,1,1),(2,2,1,1,2),(3,3,1,1,3),(4,4,1,1,4),(5,5,1,1,5),(6,6,1,1,6),(7,7,1,1,7),(8,8,1,1,8),(9,9,1,1,9),(10,10,1,1,10),(11,11,1,1,11),(12,12,1,1,12),(13,13,1,1,13),(14,4,1,1,14),(15,5,1,1,15),(16,8,1,1,16),(17,13,1,1,22),(18,1,1,2,10),(19,2,1,2,17),(20,3,1,2,8),(21,4,1,2,6),(22,5,1,2,7),(23,6,1,2,9),(24,7,1,2,18),(25,1,1,3,19),(26,2,1,3,20),(27,3,1,3,21),(28,4,1,3,22),(29,5,1,3,11),(30,6,1,3,12),(31,7,1,3,13),(32,8,0,2,15);
/*!40000 ALTER TABLE `item_menu` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `jornada`
--

DROP TABLE IF EXISTS `jornada`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `jornada` (
  `id_jornada` int NOT NULL AUTO_INCREMENT,
  `fecha_apertura` datetime(6) NOT NULL,
  `fecha_cierre` datetime(6) DEFAULT NULL,
  `estado` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `punto_venta_id` int NOT NULL,
  `usuario_apertura_id` int NOT NULL,
  `usuario_cierre_id` int DEFAULT NULL,
  PRIMARY KEY (`id_jornada`),
  KEY `jornada_punto_venta_id_06d67b01_fk_punto_venta_id_punto_venta` (`punto_venta_id`),
  KEY `jornada_usuario_apertura_id_93b0e389_fk_usuario_id_usuario` (`usuario_apertura_id`),
  KEY `jornada_usuario_cierre_id_5928f626_fk_usuario_id_usuario` (`usuario_cierre_id`),
  CONSTRAINT `jornada_punto_venta_id_06d67b01_fk_punto_venta_id_punto_venta` FOREIGN KEY (`punto_venta_id`) REFERENCES `punto_venta` (`id_punto_venta`),
  CONSTRAINT `jornada_usuario_apertura_id_93b0e389_fk_usuario_id_usuario` FOREIGN KEY (`usuario_apertura_id`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `jornada_usuario_cierre_id_5928f626_fk_usuario_id_usuario` FOREIGN KEY (`usuario_cierre_id`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `jornada`
--

LOCK TABLES `jornada` WRITE;
/*!40000 ALTER TABLE `jornada` DISABLE KEYS */;
INSERT INTO `jornada` VALUES (1,'2026-11-20 02:26:26.921509','2026-11-25 14:00:04.995468','CERRADA',2,1,1),(2,'2026-11-20 17:14:09.515627','2026-11-25 14:00:04.995468','CERRADA',1,2,1),(3,'2026-11-25 14:00:05.039470','2026-11-25 13:00:04.995468','CERRADA',1,2,1),(4,'2026-11-25 14:00:05.047470','2026-11-25 13:00:04.995468','CERRADA',2,5,1),(5,'2026-11-25 14:00:05.050470','2026-11-25 13:00:04.995468','CERRADA',3,6,1);
/*!40000 ALTER TABLE `jornada` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `menu`
--

DROP TABLE IF EXISTS `menu`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `menu` (
  `id_menu` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `activo` tinyint(1) NOT NULL,
  `punto_venta_id` int NOT NULL,
  PRIMARY KEY (`id_menu`),
  KEY `menu_punto_venta_id_a2581cfa_fk_punto_venta_id_punto_venta` (`punto_venta_id`),
  CONSTRAINT `menu_punto_venta_id_a2581cfa_fk_punto_venta_id_punto_venta` FOREIGN KEY (`punto_venta_id`) REFERENCES `punto_venta` (`id_punto_venta`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `menu`
--

LOCK TABLES `menu` WRITE;
/*!40000 ALTER TABLE `menu` DISABLE KEYS */;
INSERT INTO `menu` VALUES (1,'Carta Restaurante Principal',1,1),(2,'Carta Heladería Safari',1,2),(3,'Carta Punto Peluches & Souvenirs',1,3);
/*!40000 ALTER TABLE `menu` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `mesa`
--

DROP TABLE IF EXISTS `mesa`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `mesa` (
  `id_mesa` int NOT NULL AUTO_INCREMENT,
  `numero_mesa` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `capacidad` int unsigned NOT NULL,
  `activa` tinyint(1) NOT NULL,
  `punto_venta_id` int NOT NULL,
  `mesa_principal_id` int DEFAULT NULL,
  PRIMARY KEY (`id_mesa`),
  UNIQUE KEY `mesa_punto_venta_id_numero_mesa_4122e67e_uniq` (`punto_venta_id`,`numero_mesa`),
  KEY `mesa_mesa_principal_id_78ace064_fk_mesa_id_mesa` (`mesa_principal_id`),
  CONSTRAINT `mesa_mesa_principal_id_78ace064_fk_mesa_id_mesa` FOREIGN KEY (`mesa_principal_id`) REFERENCES `mesa` (`id_mesa`),
  CONSTRAINT `mesa_punto_venta_id_f2be5840_fk_punto_venta_id_punto_venta` FOREIGN KEY (`punto_venta_id`) REFERENCES `punto_venta` (`id_punto_venta`),
  CONSTRAINT `mesa_chk_1` CHECK ((`capacidad` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=58 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `mesa`
--

LOCK TABLES `mesa` WRITE;
/*!40000 ALTER TABLE `mesa` DISABLE KEYS */;
INSERT INTO `mesa` VALUES (1,'A1',4,1,1,NULL),(2,'A2',4,1,1,NULL),(3,'A3',4,1,1,NULL),(4,'A4',4,1,1,NULL),(5,'A5',4,1,1,NULL),(6,'A6',4,1,1,NULL),(7,'B1',4,1,1,NULL),(8,'B2',4,1,1,NULL),(9,'B3',4,1,1,NULL),(10,'B4',4,1,1,NULL),(11,'B5',4,1,1,NULL),(12,'B6',4,1,1,NULL),(13,'C1',4,1,1,NULL),(14,'C2',4,1,1,NULL),(15,'C3',4,1,1,NULL),(16,'C4',4,1,1,NULL),(17,'C5',4,1,1,NULL),(18,'C6',4,1,1,NULL),(19,'A7',4,1,1,NULL),(20,'B7',4,1,1,NULL),(21,'C7',4,1,1,NULL),(22,'D1',4,1,1,NULL),(23,'D2',4,1,1,NULL),(24,'D3',4,1,1,NULL),(25,'D4',4,1,1,NULL),(26,'D5',4,1,1,NULL),(27,'D6',4,1,1,NULL),(28,'D7',4,1,1,NULL),(29,'E1',4,1,1,NULL),(30,'E2',4,1,1,NULL),(31,'E3',4,1,1,NULL),(32,'E4',4,1,1,NULL),(33,'E5',4,1,1,NULL),(34,'E6',4,1,1,NULL),(35,'E7',4,1,1,NULL),(36,'F1',4,0,1,NULL),(37,'F2',4,0,1,NULL),(38,'F3',4,0,1,NULL),(39,'F4',4,0,1,NULL),(40,'F5',4,0,1,NULL),(41,'F6',4,0,1,NULL),(42,'F7',4,0,1,NULL),(43,'G1',4,0,1,NULL),(44,'G2',4,0,1,NULL),(45,'G3',4,0,1,NULL),(46,'G4',4,0,1,NULL),(47,'G5',4,0,1,NULL),(48,'G6',4,0,1,NULL),(49,'G7',4,0,1,NULL),(50,'H1',4,0,1,NULL),(51,'H2',4,0,1,NULL),(52,'H3',4,0,1,NULL),(53,'H4',4,0,1,NULL),(54,'H5',4,0,1,NULL),(55,'H6',4,0,1,NULL),(56,'H7',4,0,1,NULL);
/*!40000 ALTER TABLE `mesa` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `movimiento_caja`
--

DROP TABLE IF EXISTS `movimiento_caja`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `movimiento_caja` (
  `id_movimiento` int NOT NULL AUTO_INCREMENT,
  `tipo_movimiento` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `monto` decimal(10,2) NOT NULL,
  `motivo` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `fecha_hora` datetime(6) NOT NULL,
  `caja_id` int NOT NULL,
  PRIMARY KEY (`id_movimiento`),
  KEY `movimiento_caja_caja_id_3c69280a_fk_caja_id_caja` (`caja_id`),
  CONSTRAINT `movimiento_caja_caja_id_3c69280a_fk_caja_id_caja` FOREIGN KEY (`caja_id`) REFERENCES `caja` (`id_caja`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `movimiento_caja`
--

LOCK TABLES `movimiento_caja` WRITE;
/*!40000 ALTER TABLE `movimiento_caja` DISABLE KEYS */;
INSERT INTO `movimiento_caja` VALUES (1,'VENTA',9990.00,'Cobro Venta #1','2026-11-20 17:18:45.873089',1),(2,'VENTA',14990.00,'Cobro Venta #2','2026-11-20 17:19:39.418309',1),(3,'VENTA',9990.00,'Cobro Venta #3','2026-11-20 17:22:53.108929',1),(4,'VENTA',21000.00,'Cobro Venta #5','2026-11-25 14:00:05.069466',3),(5,'VENTA',13500.00,'Cobro Venta #9','2026-11-25 14:00:05.151471',4),(6,'VENTA',37980.00,'Cobro Venta #12','2026-11-25 14:00:05.185191',5);
/*!40000 ALTER TABLE `movimiento_caja` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pedido`
--

DROP TABLE IF EXISTS `pedido`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pedido` (
  `id_pedido` int NOT NULL AUTO_INCREMENT,
  `estado` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `fecha_registro` datetime(6) NOT NULL,
  `fecha_preparado` datetime(6) DEFAULT NULL,
  `fecha_entrega` datetime(6) DEFAULT NULL,
  `venta_id` int NOT NULL,
  PRIMARY KEY (`id_pedido`),
  UNIQUE KEY `venta_id` (`venta_id`),
  KEY `idx_pedido_estado_fecha` (`estado`,`fecha_registro`),
  CONSTRAINT `pedido_venta_id_d2f1bece_fk_venta_id_venta` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`id_venta`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pedido`
--

LOCK TABLES `pedido` WRITE;
/*!40000 ALTER TABLE `pedido` DISABLE KEYS */;
INSERT INTO `pedido` VALUES (1,'ENTREGADO','2026-11-22 15:14:13.444059','2026-11-22 15:25:13.444059','2026-11-22 15:29:13.444059',1),(2,'ENTREGADO','2026-11-22 15:14:15.925004','2026-11-22 15:23:15.925004','2026-11-22 15:27:15.925004',2),(3,'ENTREGADO','2026-11-22 15:23:13.444059','2026-11-22 15:30:13.444059','2026-11-22 15:34:13.444059',3),(4,'ENTREGADO','2026-11-25 13:34:04.995468','2026-11-25 13:41:04.995468','2026-11-25 13:45:04.995468',5),(5,'ENTREGADO','2026-11-25 13:31:04.995468','2026-11-25 13:41:04.995468','2026-11-25 13:45:04.995468',6),(6,'ENTREGADO','2026-11-25 13:37:04.995468','2026-11-25 13:42:04.995468','2026-11-25 13:45:04.995468',7),(7,'ENTREGADO','2026-11-25 13:36:04.995468','2026-11-25 13:42:04.995468','2026-11-25 13:45:04.995468',8);
/*!40000 ALTER TABLE `pedido` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `producto`
--

DROP TABLE IF EXISTS `producto`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `producto` (
  `id_producto` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `descripcion` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `tipo_producto` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `precio` decimal(10,2) NOT NULL,
  `activo` tinyint(1) NOT NULL,
  PRIMARY KEY (`id_producto`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `producto`
--

LOCK TABLES `producto` WRITE;
/*!40000 ALTER TABLE `producto` DISABLE KEYS */;
INSERT INTO `producto` VALUES (1,'Hamburguesa Safari Angus','Carne Angus 200g, queso cheddar, cebolla caramelizada y papas','ELABORACION_PROPIA',8500.00,1),(2,'Pizza Familiar Selvática','Masa a la piedra, salsa pomodoro, queso mozzarella, jamón y champiñones','ELABORACION_PROPIA',12990.00,1),(3,'Sándwich Mechada Italiana','Carne mechada casera, palta fresca, tomate y mayonesa','ELABORACION_PROPIA',7990.00,1),(4,'Papas Rústicas Safari','Papas rústicas sazonadas al romero con salsa queso cheddar','ELABORACION_PROPIA',4500.00,1),(5,'Menú Infantil Cachorro','Nuggets de pollo crocantes con papas fritas y salsa dulce','ELABORACION_PROPIA',5990.00,1),(6,'Bebida en Lata 350cc','Coca-Cola, Fanta, Sprite o Zero','TERMINADO',2000.00,1),(7,'Agua Mineral 500cc','Con gas o sin gas','TERMINADO',1500.00,1),(8,'Jugo Natural 400cc','Frutilla, naranja o piña natural','TERMINADO',2800.00,1),(9,'Café Espresso / Americano','Grano seleccionado 100% arábica','TERMINADO',2200.00,1),(10,'Helado Artesanal Doble','Sabores variados en cono o vaso','TERMINADO',3500.00,1),(11,'Ticket Safari Grandes Felinos','Pase de ingreso con vehículo protegido al área de leones y tigres','TICKET_ACTIVIDAD',6000.00,1),(12,'Ticket Safari Herbívoros','Pase de alimentación e interacción con jirafas, cebras y ciervos','TICKET_ACTIVIDAD',5000.00,1),(13,'Tour Safari Completo','Acceso guiado integral a todas las atracciones del parque','TICKET_ACTIVIDAD',12000.00,1),(14,'Completo Italiano Safari','Vienesa artesanal en pan frica con palta, tomate y mayonesa casera','ELABORACION_PROPIA',3500.00,1),(15,'Churrasco Italiano','Láminas de vacuno a la plancha, palta, tomate y mayonesa','ELABORACION_PROPIA',6990.00,1),(16,'Empanada de Pino Artesanal','Empanada tradicional horneada al estilo campo chileno','ELABORACION_PROPIA',2800.00,1),(17,'Paleta Helada Safari','Paleta frutal artesanal sabor mango, frambuesa o chocolate','TERMINADO',2500.00,1),(18,'Snacks Papas Fritas','Bolsa individual crujiente 85g','TERMINADO',1800.00,1),(19,'Peluche León Safari','Peluche oficial de colección 30 cm suave al tacto','TERMINADO',14990.00,1),(20,'Llavero Jirafa Safari','Llavero metálico y goma oficial Parque Safari','TERMINADO',3990.00,1),(21,'Gorro Explorador Safari','Sombrero safari con ventilación y cordón ajustable','TERMINADO',9990.00,1),(22,'Ticket Tirolesa Safari','Descenso guiado en tirolesa panorámica sobre el parque','TICKET_ACTIVIDAD',7000.00,1);
/*!40000 ALTER TABLE `producto` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `punto_venta`
--

DROP TABLE IF EXISTS `punto_venta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `punto_venta` (
  `id_punto_venta` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ubicacion` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `activo` tinyint(1) NOT NULL,
  PRIMARY KEY (`id_punto_venta`),
  UNIQUE KEY `nombre` (`nombre`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `punto_venta`
--

LOCK TABLES `punto_venta` WRITE;
/*!40000 ALTER TABLE `punto_venta` DISABLE KEYS */;
INSERT INTO `punto_venta` VALUES (1,'Restaurante Principal','Zona Central - Patio de Comidas',1),(2,'Heladería Safari','Costado Laguna de Aves',1),(3,'Punto Peluches & Souvenirs','Salida Recorrido Felinos',1);
/*!40000 ALTER TABLE `punto_venta` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `registro_auditoria`
--

DROP TABLE IF EXISTS `registro_auditoria`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `registro_auditoria` (
  `id_registro` int NOT NULL AUTO_INCREMENT,
  `tabla_afectada` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `id_registro_afectado` int unsigned NOT NULL,
  `accion` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `datos_anteriores` json DEFAULT NULL,
  `datos_nuevos` json DEFAULT NULL,
  `fecha_hora` datetime(6) NOT NULL,
  `usuario_id` int DEFAULT NULL,
  PRIMARY KEY (`id_registro`),
  KEY `registro_auditoria_usuario_id_b67b1b25_fk_usuario_id_usuario` (`usuario_id`),
  CONSTRAINT `registro_auditoria_usuario_id_b67b1b25_fk_usuario_id_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `registro_auditoria_chk_1` CHECK ((`id_registro_afectado` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `registro_auditoria`
--

LOCK TABLES `registro_auditoria` WRITE;
/*!40000 ALTER TABLE `registro_auditoria` DISABLE KEYS */;
INSERT INTO `registro_auditoria` VALUES (1,'usuario',1,'LOGIN',NULL,'{\"ip\": \"127.0.0.1\", \"username\": \"admin_safari\"}','2026-11-20 01:00:26.519846',1),(2,'jornada',1,'APERTURA_JORNADA',NULL,'{\"id_jornada\": 1, \"punto_venta\": \"Heladería Safari\"}','2026-11-20 02:26:26.929963',1),(3,'usuario',1,'LOGIN',NULL,'{\"ip\": \"127.0.0.1\", \"rol\": \"Administrador\", \"username\": \"admin_safari\"}','2026-11-20 02:26:40.234138',1),(4,'usuario',1,'LOGIN',NULL,'{\"ip\": \"127.0.0.1\", \"rol\": \"Administrador\", \"username\": \"admin_safari\"}','2026-11-20 17:06:56.385932',1),(5,'usuario',1,'LOGOUT','{\"username\": \"admin_safari\"}',NULL,'2026-11-20 17:12:22.534891',1),(6,'usuario',0,'INTENTO_LOGIN_FALLIDO',NULL,'{\"ip\": \"127.0.0.1\", \"intento\": 1, \"username\": \"cajero1\"}','2026-11-20 17:12:42.449061',NULL),(7,'usuario',0,'INTENTO_LOGIN_FALLIDO',NULL,'{\"ip\": \"127.0.0.1\", \"intento\": 2, \"username\": \"cajero1\"}','2026-11-20 17:12:58.665238',NULL),(8,'usuario',2,'LOGIN',NULL,'{\"ip\": \"127.0.0.1\", \"rol\": \"Cajero\", \"username\": \"cajero1\"}','2026-11-20 17:13:24.692305',2),(9,'jornada',2,'APERTURA_JORNADA',NULL,'{\"id_jornada\": 2, \"punto_venta\": \"Restaurante Principal\"}','2026-11-20 17:14:09.523640',2),(10,'caja',1,'APERTURA_CAJA',NULL,'{\"caja_id\": 1, \"monto_inicial\": \"50000\"}','2026-11-20 17:14:27.186843',2),(11,'usuario',1,'LOGOUT','{\"username\": \"admin_safari\"}',NULL,'2026-11-20 17:15:17.777440',1),(12,'usuario',3,'LOGIN',NULL,'{\"ip\": \"127.0.0.1\", \"rol\": \"Mesero\", \"username\": \"mesero1\"}','2026-11-20 17:15:36.685838',3),(13,'usuario',2,'LOGIN',NULL,'{\"ip\": \"127.0.0.1\", \"rol\": \"Cajero\", \"username\": \"cajero1\"}','2026-11-20 17:16:59.666077',2),(14,'usuario',3,'LOGOUT','{\"username\": \"mesero1\"}',NULL,'2026-11-20 17:17:54.853826',3),(15,'venta',1,'CONFIRMAR_VENTA',NULL,'{\"barra\": true, \"folio\": \"A00001\", \"total\": \"9990.00\", \"cocina\": true, \"medio_pago\": \"EFECTIVO\", \"consumo_interno\": false}','2026-11-20 17:18:45.884091',2),(16,'venta',2,'CONFIRMAR_VENTA',NULL,'{\"barra\": true, \"folio\": \"A00002\", \"total\": \"14990.00\", \"cocina\": true, \"medio_pago\": \"EFECTIVO\", \"consumo_interno\": false}','2026-11-20 17:19:39.429291',2),(17,'usuario',0,'INTENTO_LOGIN_FALLIDO',NULL,'{\"ip\": \"127.0.0.1\", \"intento\": 1, \"username\": \"cocina1\"}','2026-11-20 17:20:03.049720',NULL),(18,'usuario',0,'INTENTO_LOGIN_FALLIDO',NULL,'{\"ip\": \"127.0.0.1\", \"intento\": 1, \"username\": \"cocinero1\"}','2026-11-20 17:20:20.781740',NULL),(19,'usuario',4,'LOGIN',NULL,'{\"ip\": \"127.0.0.1\", \"rol\": \"Cocinero\", \"username\": \"cocinero1\"}','2026-11-20 17:20:36.186203',4),(20,'pedido',1,'MARCAR_PREPARADO',NULL,'{\"estado\": \"PREPARADO\", \"fecha_preparado\": \"2026-11-20 17:20:53.214224+00:00\"}','2026-11-20 17:20:53.221238',4),(21,'venta',3,'CONFIRMAR_VENTA',NULL,'{\"barra\": true, \"folio\": \"A00003\", \"total\": \"9990.00\", \"cocina\": true, \"medio_pago\": \"EFECTIVO\", \"consumo_interno\": false}','2026-11-20 17:22:53.115906',2),(22,'usuario',2,'LOGOUT','{\"username\": \"cajero1\"}',NULL,'2026-11-20 17:23:22.525474',2),(23,'usuario',4,'LOGIN',NULL,'{\"ip\": \"127.0.0.1\", \"rol\": \"Cocinero\", \"username\": \"cocinero1\"}','2026-11-20 17:23:37.363528',4),(24,'pedido',3,'MARCAR_PREPARADO',NULL,'{\"estado\": \"PREPARADO\", \"fecha_preparado\": \"2026-11-20 17:23:45.914281+00:00\"}','2026-11-20 17:23:45.923457',4),(25,'pedido',2,'MARCAR_PREPARADO',NULL,'{\"estado\": \"PREPARADO\", \"fecha_preparado\": \"2026-11-20 17:23:48.851971+00:00\"}','2026-11-20 17:23:48.856947',4),(26,'sistema',0,'INICIALIZACION_SISTEMA',NULL,'{\"total_ventas\": 12, \"jornadas_abiertas\": 0}','2026-11-25 14:00:05.248871',1),(27,'usuario',1,'LOGIN',NULL,'{\"ip\": \"127.0.0.1\", \"rol\": \"Administrador\", \"username\": \"admin_safari\"}','2026-11-25 16:09:33.366017',1);
/*!40000 ALTER TABLE `registro_auditoria` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `rol`
--

DROP TABLE IF EXISTS `rol`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `rol` (
  `id_rol` int NOT NULL AUTO_INCREMENT,
  `nombre_rol` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `descripcion` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id_rol`),
  UNIQUE KEY `nombre_rol` (`nombre_rol`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `rol`
--

LOCK TABLES `rol` WRITE;
/*!40000 ALTER TABLE `rol` DISABLE KEYS */;
INSERT INTO `rol` VALUES (1,'Administrador','Control total de configuración, usuarios, catálogo y auditoría'),(2,'Cajero','Gestión de jornadas, cajas individuales, ventas y emisión de comprobantes'),(3,'Mesero','Asignación de mesas, consulta de pedidos y confirmación de entrega'),(4,'Cocinero','Monitoreo de pedidos en cocina y preparación de ítems de elaboración propia');
/*!40000 ALTER TABLE `rol` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `safari_cache_table`
--

DROP TABLE IF EXISTS `safari_cache_table`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `safari_cache_table` (
  `cache_key` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `value` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `expires` datetime(6) NOT NULL,
  PRIMARY KEY (`cache_key`),
  KEY `safari_cache_table_expires` (`expires`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `safari_cache_table`
--

LOCK TABLES `safari_cache_table` WRITE;
/*!40000 ALTER TABLE `safari_cache_table` DISABLE KEYS */;
/*!40000 ALTER TABLE `safari_cache_table` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuario`
--

DROP TABLE IF EXISTS `usuario`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario` (
  `password` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `id_usuario` int NOT NULL AUTO_INCREMENT,
  `username` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `nombre_completo` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `activo` tinyint(1) NOT NULL,
  `habilitado_consumo_interno` tinyint(1) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `fecha_creacion` datetime(6) NOT NULL,
  `punto_venta_id` int DEFAULT NULL,
  `rol_id` int DEFAULT NULL,
  PRIMARY KEY (`id_usuario`),
  UNIQUE KEY `username` (`username`),
  KEY `usuario_punto_venta_id_778e4982_fk_punto_venta_id_punto_venta` (`punto_venta_id`),
  KEY `usuario_rol_id_ac58b608_fk_rol_id_rol` (`rol_id`),
  CONSTRAINT `usuario_punto_venta_id_778e4982_fk_punto_venta_id_punto_venta` FOREIGN KEY (`punto_venta_id`) REFERENCES `punto_venta` (`id_punto_venta`),
  CONSTRAINT `usuario_rol_id_ac58b608_fk_rol_id_rol` FOREIGN KEY (`rol_id`) REFERENCES `rol` (`id_rol`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuario`
--

LOCK TABLES `usuario` WRITE;
/*!40000 ALTER TABLE `usuario` DISABLE KEYS */;
INSERT INTO `usuario` VALUES ('pbkdf2_sha256$1000000$FZyLIq87INZWOCYsmimX2S$ulEmXkDc4dYls3r6NYV2kIjhndhyCtXVMOwSibG5go0=','2026-11-25 16:09:33.356633',1,1,'admin_safari','Administrador General',1,0,1,'2026-11-20 00:28:58.943643',NULL,1),('pbkdf2_sha256$1000000$peY5SEw5nHf4lsAUugV0qL$fd4zowK9ObQPR4Xs9Rbu14TdlXUgKXlyAfMlo5+CjOo=','2026-11-22 15:30:26.076486',0,2,'cajero1','Carlos Muñoz (Restaurante)',1,0,0,'2026-11-20 00:29:00.565341',1,2),('pbkdf2_sha256$1000000$KXsvrumii504kWq6YfIgy1$1XvoJtqHDbm8SNRVF7P+WFrEY+J5C1Xqn2hekr8sMeg=','2026-11-22 15:29:46.274509',0,3,'mesero1','Matías Pérez (Salón)',1,0,0,'2026-11-20 00:29:02.308062',1,3),('pbkdf2_sha256$1000000$8r4yuw5mVHuTvttG42v7hD$TQ3J+0+2LV2GbPx+A3+i+t4SS4gy1jMl+vEPADfMcBA=','2026-11-22 15:29:40.915393',0,4,'cocinero1','Gonzalo Morales (Cocina)',1,0,0,'2026-11-20 00:29:03.928671',1,4),('pbkdf2_sha256$1000000$HnJyPCE7jjffEsqfZzzvuU$AD+eqFoihW7DvpuTlOhYuE9ox3WkMTEBuSyz/uJLP1k=',NULL,0,5,'cajero2','Valeria Rojas (Heladería)',1,0,0,'2026-11-25 13:58:39.526501',2,2),('pbkdf2_sha256$1000000$Cg2aUQnoeyvb6laa4GVLxD$xKRhF055ybqxAy+8gdTowzIlOGEo0ychS+mZ8t9qxgo=',NULL,0,6,'cajero3','Diego Fuentes (Souvenirs)',1,0,0,'2026-11-25 13:58:41.163223',3,2);
/*!40000 ALTER TABLE `usuario` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuario_groups`
--

DROP TABLE IF EXISTS `usuario_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `usuario_groups_usuario_id_group_id_2e3cd638_uniq` (`usuario_id`,`group_id`),
  KEY `usuario_groups_group_id_c67c8651_fk_auth_group_id` (`group_id`),
  CONSTRAINT `usuario_groups_group_id_c67c8651_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `usuario_groups_usuario_id_161fc80c_fk_usuario_id_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuario_groups`
--

LOCK TABLES `usuario_groups` WRITE;
/*!40000 ALTER TABLE `usuario_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `usuario_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuario_user_permissions`
--

DROP TABLE IF EXISTS `usuario_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `usuario_user_permissions_usuario_id_permission_id_3db58b8c_uniq` (`usuario_id`,`permission_id`),
  KEY `usuario_user_permiss_permission_id_a8893ce7_fk_auth_perm` (`permission_id`),
  CONSTRAINT `usuario_user_permiss_permission_id_a8893ce7_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `usuario_user_permiss_usuario_id_693d9c50_fk_usuario_i` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuario_user_permissions`
--

LOCK TABLES `usuario_user_permissions` WRITE;
/*!40000 ALTER TABLE `usuario_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `usuario_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `venta`
--

DROP TABLE IF EXISTS `venta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `venta` (
  `id_venta` int NOT NULL AUTO_INCREMENT,
  `fecha_hora` datetime(6) NOT NULL,
  `total` decimal(10,2) NOT NULL,
  `medio_pago` varchar(25) COLLATE utf8mb4_unicode_ci NOT NULL,
  `modalidad_atencion` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `estado` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `caja_id` int NOT NULL,
  `usuario_consumidor_id` int DEFAULT NULL,
  PRIMARY KEY (`id_venta`),
  KEY `idx_venta_caja_fecha` (`caja_id`,`fecha_hora`),
  KEY `venta_usuario_consumidor_id_33eb5696_fk_usuario_id_usuario` (`usuario_consumidor_id`),
  CONSTRAINT `venta_caja_id_ec990210_fk_caja_id_caja` FOREIGN KEY (`caja_id`) REFERENCES `caja` (`id_caja`),
  CONSTRAINT `venta_usuario_consumidor_id_33eb5696_fk_usuario_id_usuario` FOREIGN KEY (`usuario_consumidor_id`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `venta`
--

LOCK TABLES `venta` WRITE;
/*!40000 ALTER TABLE `venta` DISABLE KEYS */;
INSERT INTO `venta` VALUES (1,'2026-11-22 15:27:14.793886',9990.00,'EFECTIVO','CON_MESA','REGISTRADA',1,NULL),(2,'2026-11-22 15:27:14.793886',14990.00,'EFECTIVO','CON_MESA','REGISTRADA',1,NULL),(3,'2026-11-22 15:27:14.793886',9990.00,'EFECTIVO','VENTA_RAPIDA','REGISTRADA',1,NULL),(4,'2026-11-22 15:29:13.470060',1500.00,'CONSUMO_INTERNO','VENTA_RAPIDA','REGISTRADA',2,3),(5,'2026-11-25 14:00:05.057467',21000.00,'EFECTIVO','CON_MESA','REGISTRADA',3,NULL),(6,'2026-11-25 14:00:05.094468',21390.00,'DEBITO','CON_MESA','REGISTRADA',3,NULL),(7,'2026-11-25 14:00:05.113468',16800.00,'TRANSFERENCIA','VENTA_RAPIDA','REGISTRADA',3,NULL),(8,'2026-11-25 14:00:05.129470',9190.00,'CONSUMO_INTERNO','VENTA_RAPIDA','REGISTRADA',3,4),(9,'2026-11-25 14:00:05.144472',13500.00,'EFECTIVO','VENTA_RAPIDA','REGISTRADA',4,NULL),(10,'2026-11-25 14:00:05.156194',13600.00,'CREDITO','VENTA_RAPIDA','REGISTRADA',4,NULL),(11,'2026-11-25 14:00:05.165194',46970.00,'DEBITO','VENTA_RAPIDA','REGISTRADA',5,NULL),(12,'2026-11-25 14:00:05.179186',37980.00,'EFECTIVO','VENTA_RAPIDA','REGISTRADA',5,NULL);
/*!40000 ALTER TABLE `venta` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping routines for database 'parque_safari_db'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-25 13:42:09
