from django.contrib import admin
from .models import Categoria, Articulo, Beneficiario, Movimiento

# Personalizar el título del panel de administración para Tlilapan
admin.site.site_header = "Sistema DIF Tlilapan - Administración"
admin.site.site_title = "Portal DIF"
admin.site.index_title = "Panel de Control General"

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)

@admin.register(Articulo)
class ArticuloAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria', 'stock_actual', 'unidad_medida')
    list_filter = ('categoria', 'unidad_medida')
    search_fields = ('nombre',)
    readonly_fields = ('stock_actual',)

@admin.register(Beneficiario)
class BeneficiarioAdmin(admin.ModelAdmin):
    list_display = ('nombre_completo', 'curp', 'comunidad', 'telefono')
    search_fields = ('nombre_completo', 'curp', 'comunidad')
    list_filter = ('comunidad',)

@admin.register(Movimiento)
class MovimientoAdmin(admin.ModelAdmin):
    list_display = ('folio', 'fecha', 'tipo', 'articulo', 'cantidad', 'beneficiario')
    list_filter = ('tipo', 'fecha', 'articulo')
    search_fields = ('folio', 'articulo__nombre', 'beneficiario__nombre_completo', 'donacion_origen')
    # Hacemos que el folio sea de solo lectura para que el sistema lo genere solito de forma segura
    readonly_fields = ('folio',)