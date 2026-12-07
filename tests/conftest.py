import pytest
from decimal import Decimal
from django.core.cache import cache
from django.core.management import call_command
from django.db import connection
from django.test import Client

from usuarios.models import Rol, Usuario
from catalogo.models import PuntoVenta, Producto, Menu, ItemMenu
from caja.models import Jornada, Caja
from mesas.models import Mesa


@pytest.fixture(autouse=True)
def limpiar_cache(db):
    """Garantiza tabla de caché compartida y aislamiento de bloqueos por fuerza bruta entre pruebas."""
    if 'safari_cache_table' not in connection.introspection.table_names():
        call_command('createcachetable')
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def roles(db):
    return {
        'admin': Rol.objects.create(nombre_rol='Administrador', descripcion='Administrador general'),
        'cajero': Rol.objects.create(nombre_rol='Cajero', descripcion='Operador de caja y POS'),
        'mesero': Rol.objects.create(nombre_rol='Mesero', descripcion='Atención de salón y mesas'),
        'cocinero': Rol.objects.create(nombre_rol='Cocinero', descripcion='Monitor y preparación de comandas en cocina'),
    }


@pytest.fixture
def punto_venta(db):
    return PuntoVenta.objects.create(
        nombre='Restaurante Principal',
        ubicacion='Sector Central Parque Safari',
        activo=True,
    )


@pytest.fixture
def usuarios_sistema(db, roles, punto_venta):
    admin = Usuario.objects.create_superuser(
        username='admin_pytest',
        password='Password123!',
        nombre_completo='Administrador Safari',
    )
    admin.rol = roles['admin']
    admin.punto_venta = punto_venta
    admin.save()

    cajero = Usuario.objects.create_user(
        username='cajero_pytest',
        password='Password123!',
        nombre_completo='Carlos Cajero',
        rol=roles['cajero'],
        punto_venta=punto_venta,
        activo=True,
    )
    mesero = Usuario.objects.create_user(
        username='mesero_pytest',
        password='Password123!',
        nombre_completo='María Mesera',
        rol=roles['mesero'],
        punto_venta=punto_venta,
        activo=True,
    )
    cocinero = Usuario.objects.create_user(
        username='cocinero_pytest',
        password='Password123!',
        nombre_completo='Gonzalo Cocina',
        rol=roles['cocinero'],
        punto_venta=punto_venta,
        activo=True,
    )
    sin_rol = Usuario.objects.create_user(
        username='sinrol_pytest',
        password='Password123!',
        nombre_completo='Usuario Sin Perfil',
        rol=None,
        punto_venta=punto_venta,
        activo=True,
    )
    return {
        'admin': admin,
        'cajero': cajero,
        'mesero': mesero,
        'cocinero': cocinero,
        'sin_rol': sin_rol,
    }


@pytest.fixture
def productos_catalogo(db, punto_venta):
    lomito = Producto.objects.create(
        nombre='Lomito Safari Completo',
        descripcion='Carne a la plancha con palta y tomate',
        tipo_producto='ELABORACION_PROPIA',
        precio=Decimal('7500.00'),
        activo=True,
    )
    bebida = Producto.objects.create(
        nombre='Bebida 500ml',
        descripcion='Lata / botella helada',
        tipo_producto='TERMINADO',
        precio=Decimal('1800.00'),
        activo=True,
    )
    ticket = Producto.objects.create(
        nombre='Ticket Safari Grandes Felinos',
        descripcion='Recorrido guiado',
        tipo_producto='TICKET_ACTIVIDAD',
        precio=Decimal('9000.00'),
        activo=True,
    )
    menu = Menu.objects.create(punto_venta=punto_venta, nombre='Carta Restaurante', activo=True)
    ItemMenu.objects.create(menu=menu, producto=lomito, orden=1, activo=True)
    ItemMenu.objects.create(menu=menu, producto=bebida, orden=2, activo=True)
    ItemMenu.objects.create(menu=menu, producto=ticket, orden=3, activo=True)
    return {'lomito': lomito, 'bebida': bebida, 'ticket': ticket, 'menu': menu}


@pytest.fixture
def mesas_restaurante(db, punto_venta):
    a1 = Mesa.objects.create(punto_venta=punto_venta, numero_mesa='A1', capacidad=4, activa=True)
    a2 = Mesa.objects.create(punto_venta=punto_venta, numero_mesa='A2', capacidad=4, activa=True)
    f1 = Mesa.objects.create(punto_venta=punto_venta, numero_mesa='F1', capacidad=6, activa=False)
    return {'A1': a1, 'A2': a2, 'F1': f1}


@pytest.fixture
def jornada_abierta(db, punto_venta, usuarios_sistema):
    return Jornada.objects.create(
        punto_venta=punto_venta,
        usuario_apertura=usuarios_sistema['cajero'],
        estado='ABIERTA',
    )


@pytest.fixture
def caja_abierta(db, jornada_abierta, punto_venta, usuarios_sistema):
    return Caja.objects.create(
        jornada=jornada_abierta,
        punto_venta=punto_venta,
        usuario=usuarios_sistema['cajero'],
        monto_inicial=Decimal('50000.00'),
        estado='ABIERTA',
    )


@pytest.fixture
def admin_client(usuarios_sistema):
    c = Client()
    c.force_login(usuarios_sistema['admin'])
    return c


@pytest.fixture
def cajero_client(usuarios_sistema):
    c = Client()
    c.force_login(usuarios_sistema['cajero'])
    return c


@pytest.fixture
def mesero_client(usuarios_sistema):
    c = Client()
    c.force_login(usuarios_sistema['mesero'])
    return c


@pytest.fixture
def cocinero_client(usuarios_sistema):
    c = Client()
    c.force_login(usuarios_sistema['cocinero'])
    return c
