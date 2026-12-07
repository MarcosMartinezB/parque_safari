from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from usuarios.models import Rol, Usuario
from catalogo.models import PuntoVenta, Producto, Menu, ItemMenu
from mesas.models import Mesa

class Command(BaseCommand):
    help = 'Puebla las 56 mesas oficiales (Series A1 a H7) y locales de Parque Safari'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Configurando mesas oficiales A1 a H7...'))

        pv_restaurante = PuntoVenta.objects.filter(nombre='Restaurante Principal').first()
        if not pv_restaurante:
            pv_restaurante = PuntoVenta.objects.create(
                nombre='Restaurante Principal',
                ubicacion='Zona Central - Patio de Comidas',
                activo=True
            )

        # Requerimiento 6: Mesas A1 a H7
        # Series A a E habituales (activas), F a H para alta afluencia (pueden habilitarse/deshabilitarse)
        creadas = 0
        actualizadas = 0
        for serie in ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']:
            activa_por_defecto = serie in ['A', 'B', 'C', 'D', 'E'] # F, G, H para alta concurrencia
            for num in range(1, 8):
                cod = f"{serie}{num}"
                mesa, created = Mesa.objects.get_or_create(
                    punto_venta=pv_restaurante,
                    numero_mesa=cod,
                    defaults={'capacidad': 4, 'activa': activa_por_defecto}
                )
                if created:
                    creadas += 1
                else:
                    actualizadas += 1

        self.stdout.write(self.style.SUCCESS(
            f"Mesas listas: {creadas} nuevas creadas, {actualizadas} existentes verificadas. "
            f"Series A-E (activas) y F-H (temporada alta / eventos)."
        ))
