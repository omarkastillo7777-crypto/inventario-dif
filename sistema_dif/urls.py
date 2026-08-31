from django.contrib import admin
from django.urls import path
from inventario.views import dashboard_dif, generar_vale_pdf

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', dashboard_dif, name='dashboard_dif'),
    path('vale/<int:movimiento_id>/', generar_vale_pdf, name='generar_vale_pdf'),
]