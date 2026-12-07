from functools import wraps
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect

def rol_requerido(*roles_permitidos):
    """
    Decorador que valida en servidor que:
    1. El usuario esté autenticado.
    2. Su cuenta esté activa (RN-01).
    3. Posea el rol requerido o sea superusuario/Administrador.
    En caso contrario, lanza HTTP 403 PermissionDenied impidiendo accesos por manipulación de URL.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                return redirect('login')

            if not user.activo:
                raise PermissionDenied('Tu cuenta se encuentra inactiva. Contacta al Administrador.')

            if user.is_superuser:
                return view_func(request, *args, **kwargs)

            rol_actual = user.rol.nombre_rol if user.rol else None
            if rol_actual in roles_permitidos:
                return view_func(request, *args, **kwargs)

            raise PermissionDenied(
                f'Acceso denegado: tu perfil ({rol_actual}) no tiene autorización para esta operación.'
            )
        return _wrapped_view
    return decorator
