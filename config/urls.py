from django.contrib import admin
from django.conf import settings
from django.urls import path, include, re_path
from django.contrib.staticfiles.views import serve as staticfiles_serve
from usuarios.views import panel_redireccion

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', panel_redireccion, name='home'),
    path('', include('usuarios.urls')),
    path('', include('caja.urls')),
    path('', include('ventas.urls')),
    path('', include('cocina.urls')),
    path('', include('mesas.urls')),
    path('', include('comprobantes.urls')),
    path('', include('catalogo.urls')),
    path('', include('auditoria.urls')),
]

if not settings.DEBUG:
    urlpatterns += [
        re_path(r'^static/(?P<path>.*)$', staticfiles_serve, {'insecure': True}),
    ]
