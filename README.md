# Sistema Web de Ventas y Pedidos — Parque Safari (Rancagua)

Aplicación web transaccional desarrollada en **Django 5.2** + **MySQL 8.0** para la gestión integral de puntos de venta, cajas, terminal POS táctil, salón/mesas, monitor de cocina (KDS), comprobantes térmicos de 80 mm, consumos internos y auditoría inmutable.

- **Demo en producción (HTTPS):** https://marcosmb.pythonanywhere.com/login/
- **Análisis de calidad estática (SonarQube Cloud — A/A/A, 0 hallazgos):** https://sonarcloud.io/summary/overall?id=MarcosMartinezB_parque_safari&branch=main
- **Equipo de desarrollo (Analista Programador — Proyecto Integrado `TIHV43`):**
  - Nicolás Matías González Soto
  - Marcos Sebastián Martínez Bravo
  - Giovanni Damián Riveros Norambuena

---

## Arquitectura y Módulos (8 Aplicaciones Django · 17 Tablas)

| Módulo | Responsabilidad |
| :--- | :--- |
| `usuarios` | Autenticación nominal PBKDF2-SHA256, RBAC estricto (Administrador, Cajero, Mesero, Cocinero), protección anti-fuerza bruta en caché BD y baja lógica (`RN-01`). |
| `catalogo` | Puntos de venta, productos (`ELABORACION_PROPIA`, `TERMINADO`, `TICKET_ACTIVIDAD`) y menús ordenables por local (`RN-06`, `RN-07`). |
| `caja` | Jornada diaria global (`RN-02`), doble validación escrita `'CERRAR'` (`RN-03`), caja individual por cajero, movimientos manuales y arqueo con descuadre (`RN-04`). |
| `ventas` | Terminal POS táctil, venta rápida, venta con mesa, cobro de cuentas abiertas por mesero, precio especial/convenio auditado, consumo interno (`RN-08`), anulaciones y reportes. |
| `cocina` | Monitor KDS FIFO exclusivamente para `ELABORACION_PROPIA` (`RN-05`, `RN-10`), soporte de adiciones y alertas de cancelación. |
| `mesas` | Salón A1–H7 (`RN-09`), unificación/separación de hasta 6 mesas, toma de pedidos por mesero, cuenta abierta, solicitud de cuenta, retiro sin pago (fuga) y liberación manual. |
| `comprobantes` | Emisión e impresión térmica 80 mm (Boleta Interna, Ticket Barra, Comanda Cocina) con RBAC de menor privilegio (`H-11`). |
| `auditoria` | Registro inmutable JSON (`RegistroAuditoria`) de eventos críticos financieros y operativos. |

---

## 1. Instalación y Ejecución Local (MySQL 8.0)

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
# Editar .env y definir al menos:
#   DJANGO_DEBUG=True
#   MYSQL_PASSWORD=<tu_password_mysql>

# 3. Crear base de datos en MySQL 8.0
# CREATE DATABASE parque_safari_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 4. Opción A — Migrar esquema, crear caché compartida y cargar semillas
python manage.py migrate
python manage.py createcachetable
python manage.py seed_data
python manage.py seed_mesas

#    Opción B — Importar respaldo SQL incluido (esquema DDL en parque_safari_ddl.sql)
# mysql -u root -p parque_safari_db < parque_safari_bd.sql

# 5. Ejecutar servidor local
python manage.py runserver
# Abrir en navegador: http://127.0.0.1:8000/login/
```

---

## 2. Despliegue Paso a Paso en Producción (PythonAnywhere + HTTPS)

El sistema se encuentra desplegado con HTTPS forzado en **https://marcosmb.pythonanywhere.com/login/** usando `config.settings_prod`.

> **Alcance técnico del motor SQL en alojamiento gratuito:** El motor físico principal diseñado e implementado es **MySQL 8.0** (17 tablas InnoDB en 3FN, ver `parque_safari_ddl.sql`). Debido a que el plan gratuito de PythonAnywhere restringe MySQL únicamente a planes de pago (*Upgrade required*), `config/settings_prod.py` habilita mediante `USE_SQLITE=1` el motor **SQLite** exclusivamente para la demostración pública en la nube, preservando íntegramente el modelo relacional, migraciones y reglas de negocio vía Django ORM.

### Paso A — Consola Bash (clonado, entorno virtual, `.env` y migraciones)
```bash
git clone https://github.com/MarcosMartinezB/parque_safari.git
cd parque_safari
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install "Django>=5.2,<5.3" pillow reportlab tzdata asgiref sqlparse charset-normalizer

# Crear archivo .env productivo
cat << 'EOF' > .env
DJANGO_SETTINGS_MODULE=config.settings_prod
USE_SQLITE=1
DJANGO_ALLOWED_HOSTS=MarcosMB.pythonanywhere.com,marcosmb.pythonanywhere.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://MarcosMB.pythonanywhere.com,https://marcosmb.pythonanywhere.com
EOF
echo "DJANGO_SECRET_KEY=$(python -c 'import secrets; print(secrets.token_urlsafe(50))')" >> .env

# Migrar esquema, tabla de caché, semillas y archivos estáticos (132 archivos)
export DJANGO_SETTINGS_MODULE=config.settings_prod
python manage.py migrate
python manage.py createcachetable
python manage.py seed_data
python manage.py seed_mesas
python manage.py collectstatic --noinput
```

### Paso B — Configuración del Panel Web de PythonAnywhere
1. En la pestaña **Web** → **Add a new web app** → **Manual configuration** → **Python 3.12**.
2. **Source code:** `/home/MarcosMB/parque_safari`
3. **Virtualenv:** `/home/MarcosMB/parque_safari/.venv`
4. **Static files:**
   - **URL:** `/static/`
   - **Directory:** `/home/MarcosMB/parque_safari/staticfiles`
5. **WSGI configuration file** (`/var/www/marcosmb_pythonanywhere_com_wsgi.py`):
   ```python
   import os
   import sys

   path = '/home/MarcosMB/parque_safari'
   if path not in sys.path:
       sys.path.insert(0, path)

   os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings_prod'

   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```
6. En **Security**, activar **Force HTTPS** y presionar el botón verde **Reload**.

### Paso C — Solución de Problemas Comunes (Troubleshooting)
- **Error `CSRF verification failed (403)` sobre HTTPS:** verificar que `DJANGO_CSRF_TRUSTED_ORIGINS` en `.env` incluya `https://MarcosMB.pythonanywhere.com,https://marcosmb.pythonanywhere.com` y recargar la app.
- **Estáticos sin cargar (CSS/logo 404):** ejecutar `python manage.py collectstatic --noinput` y confirmar el mapeo `/static/` → `/home/MarcosMB/parque_safari/staticfiles`.
- **Error `KeyError: 'DJANGO_SECRET_KEY'`:** confirmar que existe `.env` en `/home/MarcosMB/parque_safari/.env` con permisos de lectura.
- **Migración futura a MySQL de pago:** eliminar `USE_SQLITE=1` de `.env`, definir `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST`, instalar `mysqlclient` y ejecutar `migrate`.

---

## 3. Pruebas Automatizadas y Rendimiento

```powershell
# Suite funcional y de seguridad (41/41 pruebas en tests/ sobre MySQL 8.0)
pytest tests/ -v --cov=. --cov-report=term-missing

# Benchmark de concurrencia y estrés (PR-01 a PR-05 — 0,0 % error HTTP)
python tests/benchmark_rendimiento.py
```

---

## 4. Estructura del Proyecto

```text
parque_safari/
├── auditoria/                # Registro inmutable de eventos críticos
├── caja/                     # Jornada diaria, cajas individuales y arqueo
├── catalogo/                 # Puntos de venta, productos y menús
├── cocina/                   # Monitor KDS FIFO, adiciones y cancelaciones
├── comprobantes/             # Emisión e impresión térmica 80 mm
├── config/                   # settings.py, settings_prod.py, urls.py, wsgi.py
├── mesas/                    # Salón A1–H7, pedidos de mesero y cuentas abiertas
├── usuarios/                 # Autenticación nominal, RBAC y comandos seed_data
├── ventas/                   # Terminal POS, consumos internos y reportes
├── static/                   # CSS, JS de validaciones/paginación y logo
├── templates/                # Plantillas HTML por módulo y páginas 400/403/404/500
├── tests/                    # 41 pruebas automatizadas (pytest) y benchmark
├── manage.py
├── parque_safari_ddl.sql     # Esquema relacional DDL (17 tablas InnoDB en 3FN)
├── parque_safari_bd.sql      # Respaldo SQL con datos iniciales de demostración
├── .env.example              # Plantilla de variables de entorno (sin secretos)
├── pytest.ini
├── requirements.txt
└── sonar-project.properties  # Configuración de análisis estático SonarCloud
```
