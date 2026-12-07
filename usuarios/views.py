import json
import re
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.cache import never_cache
from django.core.cache import cache
from django.utils import timezone
from django.db.models import Sum, Count

from .models import Usuario, Rol
from .decorators import rol_requerido
from catalogo.models import PuntoVenta, Producto
from caja.models import Jornada, Caja
from ventas.models import Venta
from cocina.models import Pedido
from auditoria.models import RegistroAuditoria

def get_client_ip(request):
    """Obtiene la dirección IP real del cliente para control de accesos y auditoría"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '127.0.0.1')


@never_cache
def login_view(request):
    """
    Inicio de sesión seguro para terminales táctiles (HU-01, Sección 10.4).
    Incluye:
    - Protección contra fuerza bruta (bloqueo de 15 minutos tras 5 intentos fallidos).
    - Cifrado de credenciales PBKDF2-SHA256.
    - Mensajes genéricos anti-enumeración de usuarios.
    - Registro inmutable en auditoría.
    """
    if request.user.is_authenticated:
        return redirect('panel_redireccion')

    ip = get_client_ip(request)

    if request.method == 'POST':
        u = request.POST.get('username', '').strip()
        p = request.POST.get('password', '')

        # Clave de rastreo de intentos fallidos en caché
        lockout_key = f"lockout_{ip}_{u.lower()}"
        attempts_key = f"attempts_{ip}_{u.lower()}"

        if cache.get(lockout_key):
            messages.error(
                request,
                '⚠️ Acceso bloqueado temporalmente por seguridad tras 5 intentos fallidos. Intente nuevamente en 15 minutos.'
            )
            RegistroAuditoria.objects.create(
                usuario=None,
                tabla_afectada='usuario',
                id_registro_afectado=0,
                accion='BLOQUEO_FUERZA_BRUTA',
                datos_nuevos={'username': u, 'ip': ip, 'motivo': 'Superado límite de 5 intentos fallidos'}
            )
            return render(request, 'usuarios/login.html')

        user = authenticate(request, username=u, password=p)

        if user is not None:
            if not user.activo:
                messages.error(request, 'Esta cuenta ha sido desactivada. Comuníquese con la administración.')
                RegistroAuditoria.objects.create(
                    usuario=user,
                    tabla_afectada='usuario',
                    id_registro_afectado=user.id_usuario,
                    accion='INTENTO_LOGIN_CUENTA_INACTIVA',
                    datos_nuevos={'username': u, 'ip': ip}
                )
            else:
                # Login exitoso: limpiar contador de intentos
                cache.delete(attempts_key)
                cache.delete(lockout_key)

                login(request, user)
                RegistroAuditoria.objects.create(
                    usuario=user,
                    tabla_afectada='usuario',
                    id_registro_afectado=user.id_usuario,
                    accion='LOGIN',
                    datos_nuevos={'username': user.username, 'ip': ip, 'rol': str(user.rol)}
                )
                return redirect('panel_redireccion')
        else:
            # Incrementar contador de intentos fallidos
            intentos = cache.get(attempts_key, 0) + 1
            cache.set(attempts_key, intentos, 900) # 15 minutos de ventana

            RegistroAuditoria.objects.create(
                usuario=None,
                tabla_afectada='usuario',
                id_registro_afectado=0,
                accion='INTENTO_LOGIN_FALLIDO',
                datos_nuevos={'username': u, 'ip': ip, 'intento': intentos}
            )

            if intentos >= 5:
                cache.set(lockout_key, True, 900) # Bloqueo por 15 min
                messages.error(
                    request,
                    '⚠️ Ha superado el número máximo de intentos permitidos (5). Su acceso ha sido bloqueado temporalmente por 15 minutos.'
                )
            else:
                restantes = 5 - intentos
                messages.error(
                    request,
                    f'Credenciales incorrectas. Verifique su usuario y contraseña. (Intentos restantes antes de bloqueo: {restantes})'
                )

    response = render(request, 'usuarios/login.html')
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate, max-age=0'
    response['Pragma'] = 'no-cache'
    return response


@require_POST
def logout_view(request):
    """Cierre de sesión seguro con invalidación de caché (HU-01)"""
    if request.user.is_authenticated:
        RegistroAuditoria.objects.create(
            usuario=request.user,
            tabla_afectada='usuario',
            id_registro_afectado=request.user.id_usuario,
            accion='LOGOUT',
            datos_anteriores={'username': request.user.username}
        )
        logout(request)
    response = redirect('login')
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate, max-age=0'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response


@login_required
@require_GET
@never_cache
def panel_redireccion(request):
    """Redirige al dashboard operativo correspondiente según el rol del usuario (HU-04)"""
    user = request.user
    if user.is_superuser or (user.rol and user.rol.nombre_rol == 'Administrador'):
        return redirect('admin_panel')
    elif user.rol and user.rol.nombre_rol == 'Cajero':
        return redirect('caja_panel')
    elif user.rol and user.rol.nombre_rol == 'Mesero':
        return redirect('mesero_panel')
    elif user.rol and user.rol.nombre_rol == 'Cocinero':
        return redirect('cocina_panel')
    else:
        return render(request, 'usuarios/sin_rol.html')


def _metricas_admin_hoy():
    """Calcula los KPIs globales del día para el panel administrativo."""
    from datetime import datetime as _datetime, time as _time, timedelta as _timedelta
    hoy = timezone.localdate()
    dt_inicio = timezone.make_aware(_datetime.combine(hoy, _time.min))
    dt_fin_excl = timezone.make_aware(_datetime.combine(hoy + _timedelta(days=1), _time.min))
    ventas_hoy = Venta.objects.filter(fecha_hora__gte=dt_inicio, fecha_hora__lt=dt_fin_excl, estado='REGISTRADA')
    total_recaudado = ventas_hoy.aggregate(Sum('total'))['total__sum'] or Decimal('0.00')
    cantidad_ventas = ventas_hoy.count()
    return {
        'total_recaudado': total_recaudado,
        'cantidad_ventas': cantidad_ventas,
        'jornadas_abiertas': Jornada.objects.filter(estado='ABIERTA').count(),
        'pedidos_cocina_activos': Pedido.objects.filter(
            estado__in=['PENDIENTE', 'EN_PREPARACION', 'PREPARADO'],
            venta__estado__in=['REGISTRADA', 'ABIERTA', 'CUENTA_SOLICITADA'],
        ).count(),
    }


@login_required
@rol_requerido('Administrador')
@never_cache
def admin_panel(request):
    """Panel general de administración y métricas globales"""
    kpis = _metricas_admin_hoy()
    context = {
        **kpis,
        'total_usuarios': Usuario.objects.filter(activo=True).count(),
        'puntos_venta': PuntoVenta.objects.filter(activo=True).count(),
        'productos_activos': Producto.objects.filter(activo=True).count(),
        'ultimas_ventas': Venta.objects.select_related(
            'punto_venta', 'caja__usuario', 'caja__punto_venta', 'mesero'
        ).order_by('-fecha_hora')[:50],
        'ultimos_logs': RegistroAuditoria.objects.select_related('usuario').order_by('-fecha_hora')[:30],
    }
    return render(request, 'usuarios/admin_panel.html', context)


@login_required
@rol_requerido('Administrador')
@never_cache
def api_admin_kpis(request):
    """Retorna métricas globales en vivo para refrescar el Dashboard del Administrador."""
    kpis = _metricas_admin_hoy()
    return JsonResponse({
        'total_recaudado': int(kpis['total_recaudado']),
        'cantidad_ventas': kpis['cantidad_ventas'],
        'pedidos_cocina_activos': kpis['pedidos_cocina_activos'],
        'jornadas_abiertas': kpis['jornadas_abiertas'],
        'hora': timezone.localtime(timezone.now()).strftime('%H:%M:%S'),
    })


@login_required
@rol_requerido('Administrador')
@never_cache
def gestion_usuarios(request):
    """Gestión de usuarios y asignación de roles (HU-03)"""
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'crear':
            username = request.POST.get('username', '').strip()
            nombre = request.POST.get('nombre_completo', '').strip()
            password = request.POST.get('password', '')
            password_confirm = request.POST.get('password_confirm', '')
            rol_id = request.POST.get('rol')
            pv_id = request.POST.get('punto_venta')

            if not re.match(r'^[a-zA-Z0-9_]{3,30}$', username):
                messages.error(request, 'El nombre de usuario debe tener entre 3 y 30 caracteres (solo letras, números y guión bajo).')
            elif len(nombre) < 3 or len(nombre) > 80:
                messages.error(request, 'El nombre completo debe tener entre 3 y 80 caracteres.')
            elif len(password) < 8 or len(password) > 64:
                messages.error(request, 'La contraseña debe tener entre 8 y 64 caracteres.')
            elif password_confirm and password != password_confirm:
                messages.error(request, 'Las contraseñas ingresadas no coinciden.')
            elif not rol_id:
                messages.error(request, 'Debe asignar un rol operativo válido al usuario.')
            elif Usuario.objects.filter(username__iexact=username).exists():
                messages.error(request, f"El nombre de usuario '{username}' ya está en uso.")
            else:
                rol_obj = get_object_or_404(Rol, id_rol=rol_id)
                pv_obj = PuntoVenta.objects.filter(id_punto_venta=pv_id).first() if pv_id else None
                nuevo_u = Usuario.objects.create(
                    username=username,
                    nombre_completo=nombre,
                    rol=rol_obj,
                    punto_venta=pv_obj,
                    activo=True
                )
                nuevo_u.set_password(password)
                nuevo_u.save()
                messages.success(request, f"Usuario '{username}' creado exitosamente.")
                RegistroAuditoria.objects.create(
                    usuario=request.user,
                    tabla_afectada='usuario',
                    id_registro_afectado=nuevo_u.id_usuario,
                    accion='CREAR_USUARIO',
                    datos_nuevos={'username': username, 'rol': rol_obj.nombre_rol if rol_obj else None}
                )
        elif action == 'editar_usuario':
            u_id = request.POST.get('user_id')
            user_obj = get_object_or_404(Usuario, id_usuario=u_id)
            nombre = request.POST.get('nombre_completo', '').strip()
            rol_id = request.POST.get('rol')
            pv_id = request.POST.get('punto_venta')

            if len(nombre) < 3 or len(nombre) > 80:
                messages.error(request, 'El nombre completo debe tener entre 3 y 80 caracteres.')
            elif not rol_id:
                messages.error(request, 'Debe seleccionar un rol operativo válido.')
            else:
                rol_obj = get_object_or_404(Rol, id_rol=rol_id)
                if user_obj.id_usuario == request.user.id_usuario and rol_obj.nombre_rol != 'Administrador':
                    messages.error(request, 'No puedes quitarte el rol de Administrador mientras estás en sesión.')
                else:
                    pv_obj = PuntoVenta.objects.filter(id_punto_venta=pv_id, activo=True).first() if pv_id else None
                    datos_ant = {
                        'nombre_completo': user_obj.nombre_completo,
                        'rol': user_obj.rol.nombre_rol if user_obj.rol else None,
                        'punto_venta': user_obj.punto_venta.nombre if user_obj.punto_venta else None,
                    }
                    user_obj.nombre_completo = nombre
                    user_obj.rol = rol_obj
                    user_obj.punto_venta = pv_obj
                    user_obj.save()
                    RegistroAuditoria.objects.create(
                        usuario=request.user,
                        tabla_afectada='usuario',
                        id_registro_afectado=user_obj.id_usuario,
                        accion='MODIFICAR_USUARIO',
                        datos_anteriores=datos_ant,
                        datos_nuevos={
                            'nombre_completo': nombre,
                            'rol': rol_obj.nombre_rol,
                            'punto_venta': pv_obj.nombre if pv_obj else None,
                        }
                    )
                    messages.success(request, f"Datos de '{user_obj.username}' actualizados correctamente.")

        elif action == 'reset_password':
            u_id = request.POST.get('user_id')
            user_obj = get_object_or_404(Usuario, id_usuario=u_id)
            password = request.POST.get('password', '')
            password_confirm = request.POST.get('password_confirm', '')

            if len(password) < 8 or len(password) > 64:
                messages.error(request, 'La nueva contraseña debe tener entre 8 y 64 caracteres.')
            elif password != password_confirm:
                messages.error(request, 'Las contraseñas ingresadas no coinciden.')
            else:
                user_obj.set_password(password)
                user_obj.save()
                RegistroAuditoria.objects.create(
                    usuario=request.user,
                    tabla_afectada='usuario',
                    id_registro_afectado=user_obj.id_usuario,
                    accion='RESTABLECER_CLAVE',
                    datos_nuevos={'username': user_obj.username}
                )
                messages.success(request, f"Contraseña de '{user_obj.username}' restablecida con éxito.")

        elif action == 'toggle_activo':
            u_id = request.POST.get('user_id')
            user_obj = get_object_or_404(Usuario, id_usuario=u_id)
            if user_obj.id_usuario == request.user.id_usuario:
                messages.error(request, 'No puedes desactivar tu propia cuenta en sesión.')
            else:
                user_obj.activo = not user_obj.activo
                user_obj.save()
                estado_str = "activado" if user_obj.activo else "desactivado"
                messages.success(request, f"Usuario {user_obj.username} {estado_str}.")
                RegistroAuditoria.objects.create(
                    usuario=request.user,
                    tabla_afectada='usuario',
                    id_registro_afectado=user_obj.id_usuario,
                    accion='CAMBIAR_ESTADO_USUARIO',
                    datos_nuevos={'activo': user_obj.activo}
                )
        return redirect('gestion_usuarios')

    usuarios = Usuario.objects.select_related('rol', 'punto_venta').all().order_by('-activo', 'nombre_completo')
    roles = Rol.objects.all()
    puntos_venta = PuntoVenta.objects.filter(activo=True)
    return render(request, 'usuarios/gestion_usuarios.html', {
        'usuarios': usuarios,
        'roles': roles,
        'puntos_venta': puntos_venta,
    })
