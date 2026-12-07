from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from usuarios.models import Rol, Usuario
from catalogo.models import PuntoVenta, Producto, Menu, ItemMenu
from mesas.models import Mesa

class Command(BaseCommand):
    help = 'Carga datos iniciales (roles, usuarios, puntos de venta, catálogo, mesas)'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Iniciando carga de datos iniciales...'))

        with transaction.atomic():
            # 1. Roles del Sistema
            roles_data = [
                ('Administrador', 'Control total de configuración, usuarios, catálogo y auditoría'),
                ('Cajero', 'Gestión de jornadas, cajas individuales, ventas y emisión de comprobantes'),
                ('Mesero', 'Asignación de mesas, consulta de pedidos y confirmación de entrega'),
                ('Cocinero', 'Monitoreo de pedidos en cocina y preparación de ítems de elaboración propia'),
            ]
            roles_dict = {}
            for nombre, desc in roles_data:
                rol, _ = Rol.objects.get_or_create(
                    nombre_rol=nombre,
                    defaults={'descripcion': desc}
                )
                roles_dict[nombre] = rol
                self.stdout.write(f'  Rol configurado: {nombre}')

            # 2. Puntos de Venta
            pvs_data = [
                ('Restaurante Principal', 'Zona Central - Patio de Comidas'),
                ('Heladería Safari', 'Costado Laguna de Aves'),
                ('Punto Peluches & Souvenirs', 'Salida Recorrido Felinos'),
            ]
            pvs_dict = {}
            for nombre, ubi in pvs_data:
                pv, _ = PuntoVenta.objects.get_or_create(
                    nombre=nombre,
                    defaults={'ubicacion': ubi, 'activo': True}
                )
                pvs_dict[nombre] = pv
                self.stdout.write(f'  Punto de venta: {nombre}')

            pv_restaurante = pvs_dict['Restaurante Principal']
            pv_heladeria = pvs_dict['Heladería Safari']
            pv_souvenirs = pvs_dict['Punto Peluches & Souvenirs']

            # 3. Mesas para Restaurante Principal (Series A-E habituales, F-H alta afluencia: A1-H7)
            for serie in ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']:
                activa_defecto = serie in ('A', 'B', 'C', 'D', 'E')
                for num in range(1, 8):
                    cod = f"{serie}{num}"
                    Mesa.objects.get_or_create(
                        punto_venta=pv_restaurante,
                        numero_mesa=cod,
                        defaults={'capacidad': 4, 'activa': activa_defecto}
                    )
            self.stdout.write('  56 Mesas configuradas para Restaurante Principal (A1-E7 activas, F1-H7 alta concurrencia)')

            # 4. Catálogo de Productos (~22 productos cubriendo los 3 tipos)
            productos_data = [
                # Elaboración propia (Cocina)
                ('Hamburguesa Safari Angus', 'Carne Angus 200g, queso cheddar, cebolla caramelizada y papas', 'ELABORACION_PROPIA', Decimal('8500.00')),
                ('Pizza Familiar Selvática', 'Masa a la piedra, salsa pomodoro, queso mozzarella, jamón y champiñones', 'ELABORACION_PROPIA', Decimal('12990.00')),
                ('Sándwich Mechada Italiana', 'Carne mechada casera, palta fresca, tomate y mayonesa', 'ELABORACION_PROPIA', Decimal('7990.00')),
                ('Completo Italiano Safari', 'Vienesa artesanal en pan frica con palta, tomate y mayonesa casera', 'ELABORACION_PROPIA', Decimal('3500.00')),
                ('Churrasco Italiano', 'Láminas de vacuno a la plancha, palta, tomate y mayonesa', 'ELABORACION_PROPIA', Decimal('6990.00')),
                ('Papas Rústicas Safari', 'Papas rústicas sazonadas al romero con salsa queso cheddar', 'ELABORACION_PROPIA', Decimal('4500.00')),
                ('Menú Infantil Cachorro', 'Nuggets de pollo crocantes con papas fritas y salsa dulce', 'ELABORACION_PROPIA', Decimal('5990.00')),
                ('Empanada de Pino Artesanal', 'Empanada tradicional horneada al estilo campo chileno', 'ELABORACION_PROPIA', Decimal('2800.00')),
                # Terminados (Barra / Heladería / Souvenirs)
                ('Bebida en Lata 350cc', 'Coca-Cola, Fanta, Sprite o Zero', 'TERMINADO', Decimal('2000.00')),
                ('Agua Mineral 500cc', 'Con gas o sin gas', 'TERMINADO', Decimal('1500.00')),
                ('Jugo Natural 400cc', 'Frutilla, naranja o piña natural', 'TERMINADO', Decimal('2800.00')),
                ('Café Espresso / Americano', 'Grano seleccionado 100% arábica', 'TERMINADO', Decimal('2200.00')),
                ('Helado Artesanal Doble', 'Sabores variados en cono o vaso', 'TERMINADO', Decimal('3500.00')),
                ('Paleta Helada Safari', 'Paleta frutal artesanal sabor mango, frambuesa o chocolate', 'TERMINADO', Decimal('2500.00')),
                ('Snacks Papas Fritas', 'Bolsa individual crujiente 85g', 'TERMINADO', Decimal('1800.00')),
                ('Peluche León Safari', 'Peluche oficial de colección 30 cm suave al tacto', 'TERMINADO', Decimal('14990.00')),
                ('Llavero Jirafa Safari', 'Llavero metálico y goma oficial Parque Safari', 'TERMINADO', Decimal('3990.00')),
                ('Gorro Explorador Safari', 'Sombrero safari con ventilación y cordón ajustable', 'TERMINADO', Decimal('9990.00')),
                # Tickets de Actividad
                ('Ticket Tirolesa Safari', 'Descenso guiado en tirolesa panorámica sobre el parque', 'TICKET_ACTIVIDAD', Decimal('7000.00')),
                ('Ticket Safari Grandes Felinos', 'Pase de ingreso con vehículo protegido al área de leones y tigres', 'TICKET_ACTIVIDAD', Decimal('6000.00')),
                ('Ticket Safari Herbívoros', 'Pase de alimentación e interacción con jirafas, cebras y ciervos', 'TICKET_ACTIVIDAD', Decimal('5000.00')),
                ('Tour Safari Completo', 'Acceso guiado integral a todas las atracciones del parque', 'TICKET_ACTIVIDAD', Decimal('12000.00')),
            ]

            productos_por_nombre = {}
            for nom, desc, tipo, precio in productos_data:
                prod, _ = Producto.objects.get_or_create(
                    nombre=nom,
                    defaults={'descripcion': desc, 'tipo_producto': tipo, 'precio': precio, 'activo': True}
                )
                productos_por_nombre[nom] = prod

            self.stdout.write(f'  {len(productos_por_nombre)} Productos asegurados en catálogo')

            # 5. Menús diferenciados por Punto de Venta (Requerimiento 5)
            menus_config = [
                (
                    pv_restaurante,
                    'Carta Restaurante Principal',
                    [
                        'Hamburguesa Safari Angus', 'Pizza Familiar Selvática', 'Sándwich Mechada Italiana',
                        'Completo Italiano Safari', 'Churrasco Italiano', 'Papas Rústicas Safari',
                        'Menú Infantil Cachorro', 'Empanada de Pino Artesanal',
                        'Bebida en Lata 350cc', 'Agua Mineral 500cc', 'Jugo Natural 400cc', 'Café Espresso / Americano',
                        'Ticket Tirolesa Safari', 'Ticket Safari Grandes Felinos', 'Ticket Safari Herbívoros', 'Tour Safari Completo',
                    ],
                ),
                (
                    pv_heladeria,
                    'Carta Heladería Safari',
                    [
                        'Helado Artesanal Doble', 'Paleta Helada Safari', 'Jugo Natural 400cc',
                        'Bebida en Lata 350cc', 'Agua Mineral 500cc', 'Café Espresso / Americano', 'Snacks Papas Fritas',
                    ],
                ),
                (
                    pv_souvenirs,
                    'Carta Punto Peluches & Souvenirs',
                    [
                        'Peluche León Safari', 'Llavero Jirafa Safari', 'Gorro Explorador Safari',
                        'Ticket Tirolesa Safari', 'Ticket Safari Grandes Felinos', 'Ticket Safari Herbívoros', 'Tour Safari Completo',
                    ],
                ),
            ]
            for pv_obj, nom_menu, nombres_items in menus_config:
                menu_obj = Menu.objects.filter(punto_venta=pv_obj, activo=True).first()
                if not menu_obj:
                    menu_obj = Menu.objects.create(punto_venta=pv_obj, nombre=nom_menu, activo=True)
                for idx, nom_prod in enumerate(nombres_items, start=1):
                    prod_obj = productos_por_nombre[nom_prod]
                    ItemMenu.objects.get_or_create(
                        menu=menu_obj,
                        producto=prod_obj,
                        defaults={'orden': idx, 'activo': True}
                    )
            self.stdout.write('  3 Menús diferenciados asignados por Punto de Venta')

            # 6. Usuarios Oficiales de Prueba
            usuarios_data = [
                ('admin_safari', 'Safari2026!', 'Administrador General', 'Administrador', None, True),
                ('cajero1', 'Safari2026!', 'Carlos Muñoz (Restaurante)', 'Cajero', pv_restaurante, False),
                ('cajero2', 'Safari2026!', 'Valeria Rojas (Heladería)', 'Cajero', pv_heladeria, False),
                ('cajero3', 'Safari2026!', 'Diego Fuentes (Souvenirs)', 'Cajero', pv_souvenirs, False),
                ('mesero1', 'Safari2026!', 'Matías Pérez (Salón)', 'Mesero', pv_restaurante, False),
                ('cocinero1', 'Safari2026!', 'Gonzalo Morales (Cocina)', 'Cocinero', pv_restaurante, False),
            ]

            for username, pwd, nombre_c, rol_nom, pv_user, is_admin in usuarios_data:
                rol_obj = roles_dict[rol_nom]
                usr, created = Usuario.objects.get_or_create(
                    username=username,
                    defaults={
                        'nombre_completo': nombre_c,
                        'rol': rol_obj,
                        'punto_venta': pv_user,
                        'activo': True,
                        'is_staff': is_admin,
                        'is_superuser': is_admin,
                    }
                )
                usr.set_password(pwd)
                usr.nombre_completo = nombre_c
                usr.rol = rol_obj
                usr.punto_venta = pv_user
                usr.activo = True
                usr.save()
                self.stdout.write(f'  Usuario configurado: {username} ({rol_nom})')

        self.stdout.write(self.style.SUCCESS('¡Datos iniciales cargados con éxito!'))
