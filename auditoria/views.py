from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from usuarios.decorators import rol_requerido
from .models import RegistroAuditoria

@login_required
@rol_requerido('Administrador')
@never_cache
def panel_auditoria(request):
    """Visor administrativo de la bitácora de auditoría."""
    registros = RegistroAuditoria.objects.select_related('usuario').all().order_by('-fecha_hora')[:500]
    return render(request, 'auditoria/panel_auditoria.html', {'registros': registros})
