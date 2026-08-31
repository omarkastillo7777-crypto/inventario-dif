from django.db import models
from django.utils import timezone

class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nombre

class Articulo(models.Model):
    UNIDADES = [
        ('PZA', 'Piezas'),
        ('KG', 'Kilogramos'),
        ('LTS', 'Litros'),
        ('CJ', 'Cajas'),
    ]
    nombre = models.CharField(max_length=150)
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True)
    stock_actual = models.IntegerField(default=0)
    unidad_medida = models.CharField(max_length=3, choices=UNIDADES, default='PZA')

    def __str__(self):
        return f"{self.nombre} ({self.stock_actual} {self.unidad_medida})"

class Beneficiario(models.Model):
    nombre_completo = models.CharField(max_length=200)
    curp = models.CharField(max_length=18, unique=True)
    telefono = models.CharField(max_length=15, blank=True, null=True)
    comunidad = models.CharField(max_length=150, blank=True, null=True) # <-- Campo clave para auditorías / ORFIS

    def __str__(self):
        return f"{self.nombre_completo} - {self.curp}"

class Movimiento(models.Model):
    TIPOS = [
        ('ENTRADA', 'Entrada (Donación / Compra)'),
        ('SALIDA', 'Salida (Entrega a Beneficiario)'),
    ]
    folio = models.CharField(max_length=50, unique=True, blank=True, null=True) # Ej: SAL-DIF-2026-00145
    articulo = models.ForeignKey(Articulo, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=10, choices=TIPOS)
    cantidad = models.IntegerField()
    beneficiario = models.ForeignKey(Beneficiario, on_delete=models.SET_NULL, null=True, blank=True)
    donacion_origen = models.CharField(max_length=200, blank=True, null=True) # Trazabilidad de dónde vino
    fecha = models.DateTimeField(default=timezone.now)
    autorizado_por = models.CharField(max_length=150, default="Dirección DIF Tlilapan") # Actualizado a Tlilapan

    def save(self, *args, **kwargs):
        # Auto-generar folio único si es salida y no tiene
        if not self.folio and self.tipo == 'SALIDA':
            ultimo_id = Movimiento.objects.filter(tipo='SALIDA').count() + 1
            self.folio = f"SAL-DIF-2026-{ultimo_id:05d}"
        
        # Actualizar stock automáticamente al crear el movimiento
        if not self.pk: # Si es un registro nuevo
            if self.tipo == 'ENTRADA':
                self.articulo.stock_actual += self.cantidad
            elif self.tipo == 'SALIDA':
                self.articulo.stock_actual -= self.cantidad
            self.articulo.save()
            
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.tipo} - {self.articulo.nombre} ({self.cantidad})"