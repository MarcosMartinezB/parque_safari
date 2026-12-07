from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('panel/', views.panel_redireccion, name='panel_redireccion'),
    path('admin-dashboard/', views.admin_panel, name='admin_panel'),
    path('admin-dashboard/api/kpis/', views.api_admin_kpis, name='api_admin_kpis'),
    path('admin-usuarios/', views.gestion_usuarios, name='gestion_usuarios'),
]
