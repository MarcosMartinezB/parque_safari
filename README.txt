================================================================================
SISTEMA WEB DE VENTAS Y PEDIDOS - PARQUE SAFARI (RANCAGUA)
Guía Rápida de Instalación y Ejecución
================================================================================

REQUISITOS:
- Python 3.12 (o 3.10+)
- MySQL Server 8.0+

1. CREAR ENTORNO VIRTUAL E INSTALAR DEPENDENCIAS:
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt

2. CONFIGURAR BASE DE DATOS MYSQL:
   - Crear la base de datos:
       CREATE DATABASE parque_safari_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   - Verificar credenciales en config/settings.py (por defecto: user=root, password=inacap,
     o definir la variable de entorno MYSQL_PASSWORD).
   - Opción A (desde migraciones + semillas):
       python manage.py migrate
       python manage.py seed_data
       python manage.py seed_mesas
   - Opción B (importar respaldo incluido):
       mysql -u root -p parque_safari_db < parque_safari_bd.sql

3. EJECUTAR EL SERVIDOR LOCAL:
   python manage.py runserver
   Abrir en navegador: http://127.0.0.1:8000/login/

4. CREDENCIALES DE PRUEBA:
   Revisar el archivo credenciales_usuarios.txt

5. EJECUTAR PRUEBAS FUNCIONALES (31 tests):
   pytest tests/ -v
================================================================================
