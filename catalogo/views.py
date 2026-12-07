from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from django.db.models import Count, Q
from decimal import Decimal
from usuarios.decorators import rol_requerido
from .models import Producto, PuntoVenta, Menu, ItemMenu
from caja.models import Jornada
from auditoria.models import RegistroAuditoria

@login_required
@rol_requerido('Administrador')
@never_cache
def gestion_productos(request):
    """Administración del catálogo maestro de productos y precios (Requerimiento 8, 9)"""
    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'crear':
            nombre = request.POST.get('nombre', '').strip()
            descripcion = request.POST.get('descripcion', '').strip()
            tipo = request.POST.get('tipo_producto', '').strip()
            precio_str = request.POST.get('precio', '0').strip()

            if len(nombre) < 2 or len(nombre) > 60:
                messages.error(request, 'El nombre del producto debe tener entre 2 y 60 caracteres.')
                return redirect('gestion_productos')

            if len(descripcion) > 200:
                messages.error(request, 'La descripción no puede superar los 200 caracteres.')
                return redirect('gestion_productos')

            tipos_validos = dict(Producto.TIPOS_PRODUCTO)
            if tipo not in tipos_validos:
                messages.error(request, 'Debe seleccionar un tipo de producto válido.')
                return redirect('gestion_productos')

            try:
                precio = Decimal(precio_str)
                if precio <= 0 or precio > Decimal('10000000'):
                    raise ValueError
            except Exception:
                messages.error(request, 'El precio debe ser un valor positivo entre $1 y $10.000.000.')
                return redirect('gestion_productos')

            prod = Producto.objects.create(
                nombre=nombre,
                descripcion=descripcion,
                tipo_producto=tipo,
                precio=precio,
                activo=True
            )
            RegistroAuditoria.objects.create(
                usuario=request.user,
                tabla_afectada='producto',
                id_registro_afectado=prod.id_producto,
                accion='CREAR_PRODUCTO',
                datos_nuevos={'nombre': nombre, 'precio': str(precio), 'tipo': tipo}
            )
            messages.success(request, f"Producto '{nombre}' agregado exitosamente.")

        elif action == 'editar_precio':
            prod_id = request.POST.get('producto_id')
            nuevo_precio_str = request.POST.get('precio', '0').strip()
            prod = get_object_or_404(Producto, id_producto=prod_id)

            try:
                nuevo_precio = Decimal(nuevo_precio_str)
                if nuevo_precio <= 0 or nuevo_precio > Decimal('10000000'):
                    raise ValueError
            except Exception:
                messages.error(request, 'El precio debe ser mayor a $0 y no superar $10.000.000.')
                return redirect('gestion_productos')

            precio_anterior = prod.precio
            prod.precio = nuevo_precio
            prod.save()

            RegistroAuditoria.objects.create(
                usuario=request.user,
                tabla_afectada='producto',
                id_registro_afectado=prod.id_producto,
                accion='MODIFICAR_PRECIO_CATALOGO',
                datos_anteriores={'precio': str(precio_anterior)},
                datos_nuevos={'precio': str(nuevo_precio)}
            )
            messages.success(request, f"Precio de '{prod.nombre}' actualizado a ${nuevo_precio:,.0f}.")

        elif action == 'editar_producto':
            prod_id = request.POST.get('producto_id')
            prod = get_object_or_404(Producto, id_producto=prod_id)
            nombre = request.POST.get('nombre', '').strip()
            descripcion = request.POST.get('descripcion', '').strip()
            tipo = request.POST.get('tipo_producto', '').strip()

            if len(nombre) < 2 or len(nombre) > 60:
                messages.error(request, 'El nombre del producto debe tener entre 2 y 60 caracteres.')
                return redirect('gestion_productos')

            if len(descripcion) > 200:
                messages.error(request, 'La descripción no puede superar los 200 caracteres.')
                return redirect('gestion_productos')

            if tipo not in dict(Producto.TIPOS_PRODUCTO):
                messages.error(request, 'Debe seleccionar un tipo de producto válido.')
                return redirect('gestion_productos')

            datos_ant = {'nombre': prod.nombre, 'descripcion': prod.descripcion, 'tipo': prod.tipo_producto}
            prod.nombre = nombre
            prod.descripcion = descripcion
            prod.tipo_producto = tipo
            prod.save()

            RegistroAuditoria.objects.create(
                usuario=request.user,
                tabla_afectada='producto',
                id_registro_afectado=prod.id_producto,
                accion='MODIFICAR_PRODUCTO',
                datos_anteriores=datos_ant,
                datos_nuevos={'nombre': nombre, 'descripcion': descripcion, 'tipo': tipo}
            )
            messages.success(request, f"Producto '{prod.nombre}' actualizado exitosamente.")

        elif action == 'toggle_activo':
            prod_id = request.POST.get('producto_id')
            prod = get_object_or_404(Producto, id_producto=prod_id)
            prod.activo = not prod.activo
            prod.save()
            estado = "activado" if prod.activo else "desactivado"
            messages.success(request, f"Producto '{prod.nombre}' {estado}.")

        return redirect('gestion_productos')

    productos = Producto.objects.all().order_by('tipo_producto', 'nombre')
    return render(request, 'catalogo/gestion_productos.html', {
        'productos': productos,
        'tipos': Producto.TIPOS_PRODUCTO,
    })


@login_required
@rol_requerido('Administrador')
@never_cache
def gestion_puntos_venta(request):
    """Administración de locales y establecimientos (Requerimiento 2)"""
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'crear':
            nombre = request.POST.get('nombre', '').strip()
            ubicacion = request.POST.get('ubicacion', '').strip()
            if len(nombre) < 3 or len(nombre) > 60:
                messages.error(request, 'El nombre del punto de venta debe tener entre 3 y 60 caracteres.')
            elif len(ubicacion) > 100:
                messages.error(request, 'La ubicación no puede superar los 100 caracteres.')
            elif PuntoVenta.objects.filter(nombre__iexact=nombre).exists():
                messages.error(request, f"Ya existe un punto de venta con el nombre '{nombre}'.")
            else:
                pv = PuntoVenta.objects.create(nombre=nombre, ubicacion=ubicacion, activo=True)
                # Si existe una jornada global abierta en el parque, abrirla también en este nuevo local
                jornada_ref = Jornada.objects.filter(estado='ABIERTA').first()
                if jornada_ref:
                    Jornada.objects.create(
                        punto_venta=pv,
                        usuario_apertura=jornada_ref.usuario_apertura,
                        estado='ABIERTA'
                    )
                RegistroAuditoria.objects.create(
                    usuario=request.user,
                    tabla_afectada='punto_venta',
                    id_registro_afectado=pv.id_punto_venta,
                    accion='CREAR_PUNTO_VENTA',
                    datos_nuevos={'nombre': nombre, 'ubicacion': ubicacion}
                )
                messages.success(request, f"Punto de venta '{nombre}' creado exitosamente.")
        elif action == 'toggle_activo':
            pv_id = request.POST.get('pv_id')
            pv = get_object_or_404(PuntoVenta, id_punto_venta=pv_id)
            pv.activo = not pv.activo
            pv.save()
            messages.success(request, f"Punto de venta '{pv.nombre}' actualizado.")
        return redirect('gestion_puntos_venta')

    puntos = PuntoVenta.objects.annotate(
        mesas_activas=Count('mesas', filter=Q(mesas__activa=True))
    ).order_by('id_punto_venta')
    return render(request, 'catalogo/gestion_puntos_venta.html', {'puntos': puntos})


@login_required
@rol_requerido('Administrador')
@never_cache
def gestion_menus(request):
    """
    Requerimiento 5: Gestión de posicionamiento de productos y menús por punto de venta.
    Permite indicar cuáles son los productos y en qué orden los ofrece cada local.
    """
    puntos = PuntoVenta.objects.filter(activo=True).order_by('id_punto_venta')
    pv_id = request.GET.get('pv')
    if pv_id and str(pv_id).isdigit():
        pv_seleccionado = PuntoVenta.objects.filter(id_punto_venta=int(pv_id)).first()
    else:
        pv_seleccionado = (
            puntos.filter(nombre='Restaurante Principal').first()
            or puntos.first()
        )

    if request.method == 'POST':
        action = request.POST.get('action')
        pv_post_id = request.POST.get('pv_id')
        pv_post = get_object_or_404(PuntoVenta, id_punto_venta=pv_post_id)

        menu = Menu.objects.filter(punto_venta=pv_post, activo=True).first()
        if not menu:
            menu = Menu.objects.create(
                punto_venta=pv_post,
                nombre=f"Carta {pv_post.nombre}",
                activo=True
            )

        if action == 'toggle_item':
            prod_id = request.POST.get('producto_id')
            prod = get_object_or_404(Producto, id_producto=prod_id)
            item = ItemMenu.objects.filter(menu=menu, producto=prod).first()

            if item:
                item.activo = not item.activo
                item.save()
                estado = "habilitado" if item.activo else "deshabilitado"
                messages.success(request, f"'{prod.nombre}' {estado} en {pv_post.nombre}.")
            else:
                siguiente_orden = (menu.items.count() + 1)
                ItemMenu.objects.create(menu=menu, producto=prod, orden=siguiente_orden, activo=True)
                messages.success(request, f"'{prod.nombre}' agregado a {pv_post.nombre}.")

        elif action == 'actualizar_orden':
            prod_id = request.POST.get('producto_id')
            orden_raw = request.POST.get('orden', '').strip()
            prod = get_object_or_404(Producto, id_producto=prod_id)
            try:
                orden = int(orden_raw)
                if orden < 1 or orden > 999:
                    raise ValueError
            except ValueError:
                messages.error(request, 'La posición (orden) debe ser un número entero entre 1 y 999.')
                return redirect(f"/catalogo/menus/?pv={pv_post.id_punto_venta}")

            item, created = ItemMenu.objects.get_or_create(
                menu=menu,
                producto=prod,
                defaults={'orden': orden, 'activo': True}
            )
            if not created:
                item.orden = orden
                item.save()
            messages.success(request, f"Posición de '{prod.nombre}' actualizada a #{orden} en {pv_post.nombre}.")

        return redirect(f"/catalogo/menus/?pv={pv_post.id_punto_venta}")

    menu_actual = None
    items_menu_dict = {}
    items_by_prod = {}
    productos_habilitados_ids = set()
    if pv_seleccionado:
        menu_actual = Menu.objects.filter(punto_venta=pv_seleccionado, activo=True).first()
        if menu_actual:
            for item in menu_actual.items.all():
                items_menu_dict[item.producto_id] = item.activo
                items_by_prod[item.producto_id] = item
                if item.activo:
                    productos_habilitados_ids.add(item.producto_id)

    todos_productos = Producto.objects.filter(activo=True).order_by('tipo_producto', 'nombre')
    productos_menu_rows = []
    for p in todos_productos:
        item = items_by_prod.get(p.id_producto)
        productos_menu_rows.append({
            'producto': p,
            'en_dict': item is not None,
            'habilitado': bool(item and item.activo),
            'orden': item.orden if item else 1,
        })

    return render(request, 'catalogo/gestion_menus.html', {
        'puntos': puntos,
        'pv_seleccionado': pv_seleccionado,
        'todos_productos': todos_productos,
        'productos_menu_rows': productos_menu_rows,
        'items_menu_dict': items_menu_dict,
        'productos_habilitados_ids': productos_habilitados_ids,
    })
