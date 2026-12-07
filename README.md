# Sistema Web de Ventas y Pedidos — Parque Safari (Rancagua)

Aplicación web transaccional desarrollada en **Django 5.2** + **MySQL 8.0** para la gestión integral de puntos de venta, cajas, terminal POS táctil, salón/mesas, monitor de cocina (KDS), comprobantes térmicos de 80 mm, consumos internos y auditoría inmutable.

- **Demo en producción (HTTPS):** https://marcosmb.pythonanywhere.com/login/
- **Análisis de calidad estática (SonarCloud — A/A/A, 0 issues):** https://sonarcloud.io/summary/overall?id=MarcosMartinezB_parque_safari&branch=main
- **Equipo de desarrollo (Analista Programador — Proyecto Integrado `TIHV43`):**
  - Nicolás Matías González Soto
  - Marcos Sebastián Martínez Bravo
  - Giovanni Damián Riveros Norambuena

---

## Arquitectura y Módulos (8 Aplicaciones Django)

| Módulo | Responsabilidad |
| :--- | :--- |
| `usuarios` | Autenticación nominal PBKDF2-SHA256, RBAC estricto (Administrador, Cajero, Mesero, Cocinero), protección anti-fuerza bruta en caché BD y baja lógica (`RN-01`). |
| `catalogo` | Puntos de venta, productos (`ELABORACION_PROPIA`, `TERMINADO`, `TICKET_ACTIVIDAD`) y menús ordenables por local. |
| `caja` | Jornada diaria global (`RN-02`), doble validación escrita `'CERRAR'` (`RN-03`), caja individual por cajero, movimientos manuales y arqueo con descuadre (`RN-04`). |
| `ventas` | Terminal POS táctil, venta rápida, venta con mesa, cobro de cuentas abiertas por mesero, precio especial/convenio auditado, consumo interno (fiado), anulaciones y reportes. |
| `cocina` | Monitor KDS FIFO exclusivamente para `ELABORACION_PROPIA` (`PENDIENTE` → `EN_PREPARACION` → `PREPARADO`), soporte de adiciones y alertas de cancelación. |
| `mesas` | Salón A1–H7 (alta afluencia), unificación/separación de hasta 6 mesas, toma de pedidos por mesero, cuenta abierta, solicitud de cuenta, retiro sin pago (fuga) y liberación manual. |
| `comprobantes` | Emisión e impresión térmica 80 mm (Boleta Interna, Ticket Barra, Comanda Cocina) con RBAC de menor privilegio (`H-11`). |
| `auditoria` | Registro inmutable JSON (`RegistroAuditoria`) de eventos críticos financieros y operativos. |

---

## Instalación y Ejecución Local (MySQL 8.0)

### Requisitos
- Python 3.12+
- MySQL Server 8.0+

### Paso a paso
```powershell
# 1. Clonar repositorio y crear entorno virtual
git clone https://github.com/MarcosMartinezB/parque_safari.git
cd parque_safari
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt

# 2. Crear archivo .env local (excluido de Git)
copy .env.example .env
# Definir MYSQL_PASSWORD=<tu_password_mysql>

# 3. Crear base de datos en MySQL 8.0
# CREATE DATABASE parque_safari_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 4. Migrar, crear caché compartida y cargar datos iniciales
python manage.py migrate
python manage.py createcachetable
python manage.py seed_data
python manage.py seed_mesas

# 5. Ejecutar servidor local
python manage.py runserver
```

---

## Despliegue en Producción (PythonAnywhere)

El sistema se encuentra desplegado con HTTPS forzado en **https://marcosmb.pythonanywhere.com/login/** usando `config.settings_prod`.

> **Alcance técnico del motor de base de datos en hosting gratuito:** El motor físico principal diseñado e implementado es **MySQL 8.0** (17 tablas InnoDB en 3FN, ver `parque_safari_ddl.sql`). Debido a que el plan gratuito de PythonAnywhere restringe la activación de MySQL únicamente a planes de pago (*Upgrade required*), `config/settings_prod.py` habilita mediante `USE_SQLITE=1` el motor **SQLite** exclusivamente para la demostración pública en la nube, preservando íntegramente el modelo relacional, migraciones y reglas de negocio vía Django ORM.

### Comandos de despliegue en PythonAnywhere
```bash
git clone https://github.com/MarcosMartinezB/parque_safari.git
cd parque_safari
python3.12 -m venv .venv
source .venv/bin/activate
pip install "Django>=5.2,<5.3" pillow reportlab tzdata asgiref sqlparse charset-normalizer

# Configurar .env con DJANGO_SETTINGS_MODULE=config.settings_prod, USE_SQLITE=1,
# DJANGO_SECRET_KEY, DJANGO_ALLOWED_HOSTS y DJANGO_CSRF_TRUSTED_ORIGINS
export DJANGO_SETTINGS_MODULE=config.settings_prod
python manage.py migrate
python manage.py createcachetable
python manage.py seed_data
python manage.py seed_mesas
python manage.py collectstatic --noinput
```

---

## Pruebas Automatizadas y Rendimiento

```powershell
# Suite funcional y de seguridad (40/40 PASSED)
pytest tests/ -v --cov=. --cov-report=term-missing

# Benchmark de concurrencia y estrés (PR-01 a PR-05 — 0.0% error)
python tests/benchmark_rendimiento.py
```
