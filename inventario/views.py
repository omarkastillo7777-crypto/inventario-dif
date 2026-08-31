import qrcode
import io
import base64
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from .models import Articulo, Movimiento, Beneficiario
from django.middleware.csrf import get_token

def dashboard_dif(request):
    mensaje = ""
    tipo_alerta = ""

    # Procesar formulario cuando el usuario hace clic en "Registrar Movimiento"
    if request.method == 'POST':
        articulo_id = request.POST.get('articulo')
        tipo = request.POST.get('tipo')
        cantidad = int(request.POST.get('cantidad', 0))
        beneficiario_id = request.POST.get('beneficiario')

        if articulo_id and cantidad > 0:
            art = Articulo.objects.get(id=articulo_id)
            
            # Validación profesional: Evitar salidas mayores al stock actual
            if tipo == 'SALIDA' and cantidad > art.stock_actual:
                mensaje = f"Error: No hay suficiente stock de '{art.nombre}'. Stock actual: {art.stock_actual}."
                tipo_alerta = "danger"
            else:
                # Obtener beneficiario si se seleccionó
                ben = Beneficiario.objects.get(id=beneficiario_id) if beneficiario_id else None
                
                # Crear el movimiento (el modelo se encarga de actualizar el stock automáticamente)
                Movimiento.objects.create(
                    articulo=art,
                    tipo=tipo,
                    cantidad=cantidad,
                    beneficiario=ben
                )
                mensaje = "¡Movimiento registrado con éxito y stock actualizado!"
                tipo_alerta = "success"
        else:
            mensaje = "Por favor selecciona un artículo válido y una cantidad mayor a 0."
            tipo_alerta = "warning"

    articulos = Articulo.objects.all()
    beneficiarios = Beneficiario.objects.all()
    movimientos = Movimiento.objects.all().order_by('-fecha')[:5]
    total_articulos = articulos.count()
    total_beneficiarios = beneficiarios.count()
    
    # Obtener el token CSRF de Django para que la seguridad lo permita
    csrf_token = get_token(request)
    
    # HTML profesional con Bootstrap y Formulario Integrado
    html = f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>Sistema DIF Tlilapan - Control de Inventario</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
        <nav class="navbar navbar-dark bg-primary shadow-sm">
            <div class="container-fluid">
                <span class="navbar-brand mb-0 h1">🏛️ Sistema DIF Tlilapan - Control Profesional</span>
                <a href="/admin/" class="btn btn-light btn-sm">⚙️ Panel de Administración</a>
            </div>
        </nav>

        <div class="container my-4">
    """

    # Mostrar alertas si se envió el formulario
    if mensaje:
        html += f"""
            <div class="alert alert-{tipo_alerta} alert-dismissible fade show" role="alert">
                {mensaje}
                <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
            </div>
        """

    html += f"""
            <div class="row text-white mb-4">
                <div class="col-md-6">
                    <div class="card bg-success shadow-sm">
                        <div class="card-body">
                            <h5>📦 Artículos Registrados</h5>
                            <h2>{total_articulos}</h2>
                        </div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="card bg-info shadow-sm">
                        <div class="card-body">
                            <h5>👥 Beneficiarios Totales</h5>
                            <h2>{total_beneficiarios}</h2>
                        </div>
                    </div>
                </div>
            </div>

            <div class="card shadow-sm mb-4 border-primary">
                <div class="card-header bg-primary text-white">
                    <h5 class="mb-0">⚡ Registro Rápido de Entradas y Salidas</h5>
                </div>
                <div class="card-body bg-white">
                    <form method="POST" class="row g-3">
                        <input type="hidden" name="csrfmiddlewaretoken" value="{csrf_token}">
                        <div class="col-md-3">
                            <label class="form-label fw-bold">Artículo</label>
                            <select name="articulo" class="form-select" required>
                                <option value="">Seleccione artículo...</option>
    """
    for a in articulos:
        html += f'<option value="{a.id}">{a.nombre} (Stock: {a.stock_actual})</option>'

    html += f"""
                            </select>
                        </div>
                        <div class="col-md-2">
                            <label class="form-label fw-bold">Tipo</label>
                            <select name="tipo" class="form-select" required>
                                <option value="ENTRADA">ENTRADA (📥)</option>
                                <option value="SALIDA">SALIDA (📤)</option>
                            </select>
                        </div>
                        <div class="col-md-2">
                            <label class="form-label fw-bold">Cantidad</label>
                            <input type="number" name="cantidad" class="form-control" min="1" required>
                        </div>
                        <div class="col-md-3">
                            <label class="form-label fw-bold">Beneficiario (Opcional)</label>
                            <select name="beneficiario" class="form-select">
                                <option value="">N/A (Ninguno)</option>
    """
    for b in beneficiarios:
        html += f'<option value="{b.id}">{b.nombre_completo}</option>'

    html += f"""
                            </select>
                        </div>
                        <div class="col-md-2 d-flex align-items-end">
                            <button type="submit" class="btn btn-success w-100 fw-bold">Registrar</button>
                        </div>
                    </form>
                </div>
            </div>

            <div class="card shadow-sm mb-4">
                <div class="card-header bg-dark text-white">
                    <h5 class="mb-0">Existencias Actuales en Almacén</h5>
                </div>
                <div class="card-body p-0">
                    <table class="table table-striped mb-0 align-middle">
                        <thead class="table-light">
                            <tr>
                                <th>Artículo</th>
                                <th>Categoría</th>
                                <th>Stock Actual</th>
                                <th>Unidad de Medida</th>
                            </tr>
                        </thead>
                        <tbody>
    """
    
    if articulos.exists():
        for art in articulos:
            html += f"""
                            <tr>
                                <td><strong>{art.nombre}</strong></td>
                                <td>{art.categoria.nombre if art.categoria else 'Sin categoría'}</td>
                                <td><span class="badge bg-primary fs-6">{art.stock_actual}</span></td>
                                <td>{art.get_unidad_medida_display()}</td>
                            </tr>
            """
    else:
        html += """
                            <tr>
                                <td colspan="4" class="text-center text-muted py-4">No hay artículos registrados todavía.</td>
                            </tr>
        """
        
    html += f"""
                        </tbody>
                    </table>
                </div>
            </div>

            <div class="card shadow-sm">
                <div class="card-header bg-secondary text-white">
                    <h5 class="mb-0">Últimos Movimientos Registrados</h5>
                </div>
                <div class="card-body p-0">
                    <table class="table table-sm mb-0 align-middle">
                        <thead class="table-light">
                            <tr>
                                <th>Fecha</th>
                                <th>Tipo</th>
                                <th>Artículo</th>
                                <th>Cantidad</th>
                                <th>Beneficiario</th>
                                <th>Acción</th>
                            </tr>
                        </thead>
                        <tbody>
    """
    
    if movimientos.exists():
        for mov in movimientos:
            badge_tipo = '<span class="badge bg-success">ENTRADA</span>' if mov.tipo == 'ENTRADA' else '<span class="badge bg-danger">SALIDA</span>'
            beneficiario_nombre = mov.beneficiario.nombre_completo if mov.beneficiario else 'N/A'
            
            # Botón de vale condicional (solo para salidas)
            btn_vale = f'<a href="/vale/{mov.id}/" target="_blank" class="btn btn-sm btn-outline-dark fw-bold">🖨️ Ver Vale</a>' if mov.tipo == 'SALIDA' else '<span class="text-muted">-</span>'

            html += f"""
                            <tr>
                                <td>{mov.fecha.strftime('%d/%m/%Y %H:%M')}</td>
                                <td>{badge_tipo}</td>
                                <td>{mov.articulo.nombre}</td>
                                <td><strong>{mov.cantidad}</strong></td>
                                <td>{beneficiario_nombre}</td>
                                <td>{btn_vale}</td>
                            </tr>
            """
    else:
        html += """
                            <tr>
                                <td colspan="6" class="text-center text-muted py-3">No hay movimientos recientes.</td>
                            </tr>
        """
        
    html += """
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    """
    return HttpResponse(html)


def generar_vale_pdf(request, movimiento_id):
    # Buscamos el movimiento específico (salida de almacén)
    movimiento = get_object_or_404(Movimiento, id=movimiento_id)
    
    # Texto que contendrá el Código QR (datos verificables para auditoría)
    qr_data = (
        f"DIF TLILAPAN 2026-2029\n"
        f"VALE DE SALIDA: #{movimiento.id}\n"
        f"FECHA: {movimiento.fecha}\n"
        f"ARTICULO: {movimiento.articulo.nombre}\n"
        f"CANTIDAD: {movimiento.cantidad}\n"
        f"BENEFICIARIO: {movimiento.beneficiario if movimiento.beneficiario else 'N/A'}"
    )
    
    # Generar la imagen del Código QR en memoria
    qr = qrcode.QRCode(box_size=4, border=2)
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    qr_base64 = base64.b64encode(buffer.getvalue()).decode()

    # HTML interno del vale adaptado para impresión limpia y formal
    html_content = f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>Vale de Salida #{movimiento.id}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; color: #1e293b; }}
            .header {{ text-align: center; border-bottom: 2px solid #059669; padding-bottom: 15px; margin-bottom: 25px; }}
            .header h2 {{ color: #065f46; margin: 0; }}
            .header p {{ margin: 5px 0; color: #64748b; font-size: 0.9rem; }}
            .info-box {{ background: #f8fafc; border: 1px solid #cbd5e1; padding: 20px; border-radius: 8px; margin-bottom: 25px; }}
            .info-item {{ margin-bottom: 12px; font-size: 1rem; }}
            .info-item strong {{ color: #0f172a; }}
            .qr-container {{ text-align: center; margin-top: 30px; }}
            .qr-container img {{ width: 130px; height: 130px; }}
            .signatures {{ display: flex; justify-content: space-between; margin-top: 80px; text-align: center; }}
            .signature-line {{ border-top: 1px solid #475569; width: 250px; margin: 0 auto 5px auto; }}
        </style>
    </head>
    <body onload="window.print();">
        <div class="header">
            <h2>Sistema Municipal DIF Tlilapan</h2>
            <p>Gobierno Municipal 2026-2029 | Control de Almacén e Inventario</p>
            <h3>VALE DE SALIDA DE ALMACÉN #{movimiento.id}</h3>
        </div>

        <div class="info-box">
            <div class="info-item"><strong>Fecha de Emisión:</strong> {movimiento.fecha}</div>
            <div class="info-item"><strong>Tipo de Movimiento:</strong> {movimiento.get_tipo_display()}</div>
            <div class="info-item"><strong>Artículo Entregado:</strong> {movimiento.articulo.nombre}</div>
            <div class="info-item"><strong>Cantidad:</strong> {movimiento.cantidad} {movimiento.articulo.unidad_medida if hasattr(movimiento.articulo, 'unidad_medida') else 'Piezas'}</div>
            <div class="info-item"><strong>Beneficiario Asignado:</strong> {movimiento.beneficiario if movimiento.beneficiario else 'Ninguno (Stock general)'}</div>
        </div>

        <div class="qr-container">
            <p style="font-size: 0.85rem; color: #64748b; margin-bottom: 5px;">Código de Verificación Digital</p>
            <img src="data:image/png;base64,{qr_base64}" alt="Código QR del Movimiento">
        </div>

        <div class="signatures">
            <div>
                <div class="signature-line"></div>
                <p>Entregó (Almacén)</p>
            </div>
            <div>
                <div class="signature-line"></div>
                <p>Recibió (Beneficiario / Área)</p>
            </div>
        </div>
    </body>
    </html>
    """
    return HttpResponse(html_content)