import os
from datetime import datetime
from sqlmodel import Session
from models.engine import engine
from models.schema import Sale
from services.settings_service import SettingsService

class ReceiptService:
    @staticmethod
    def generate_txt_receipt(sale: Sale, cart_items: list[dict], doc_type: str = "TICKET", subtotal: float = 0.0, iva: float = 0.0, discount: float = 0.0):
        # Obtain company config from DB
        with Session(engine) as session:
            config = SettingsService(session).get_config()

        if "factura" in doc_type.lower():
            try:
                # ====== MODULO DE IMPRESION PDF REPORTLAB ======
                from reportlab.lib.pagesizes import letter
                from reportlab.pdfgen import canvas
                
                filename = f"Factura_{sale.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
                c = canvas.Canvas(filename, pagesize=letter)
                width, height = letter
                
                # Header Enterprise Info
                c.setFont("Helvetica-Bold", 16)
                c.drawString(50, height - 50, config.name.upper())
                
                c.setFont("Helvetica", 10)
                c.drawString(50, height - 65, f"RUT: {config.rut}")
                c.drawString(50, height - 80, f"Giro Comercial / Comercio al por Menor")
                c.drawString(50, height - 95, f"Dirección: {config.address}")
                c.drawString(50, height - 110, f"Contacto: {config.email} | Tel: {config.phone}")
                
                # Cuadro Timbre/RUT Factura Formato Chile
                c.rect(width - 250, height - 120, 200, 70)
                c.setFont("Helvetica-Bold", 14)
                c.drawCentredString(width - 150, height - 70, "R.U.T.: " + config.rut)
                stamp_title = "COPIA FACTURA ELECTR." if "COPIA" in doc_type else "FACTURA ELECTRÓNICA"
                c.drawCentredString(width - 150, height - 90, stamp_title)
                c.drawCentredString(width - 150, height - 110, f"N° {sale.id}")
                
                # Datos Cliente
                c.setFont("Helvetica-Bold", 11)
                c.drawString(50, height - 150, "Datos del Cliente / Receptor:")
                c.setFont("Helvetica", 10)
                
                customer_name = sale.customer.name if sale.customer else "Consumidor Final"
                customer_rut = sale.customer.document_id if sale.customer and sale.customer.document_id else "N/A"
                
                c.drawString(50, height - 165, f"Razón Social: {customer_name}")
                c.drawString(50, height - 180, f"RUT: {customer_rut}")
                c.drawString(350, height - 165, f"Fecha Emisión: {sale.timestamp.strftime('%d/%m/%Y %H:%M')}")
                
                if getattr(sale, 'user', None):
                     c.drawString(350, height - 180, f"Vendedor: {sale.user.name}")
                
                # Header Tabla Productos
                y = height - 230
                c.setFont("Helvetica-Bold", 10)
                c.drawString(50, y, "CANTIDAD")
                c.drawString(130, y, "DESCRIPCIÓN DEL ARTÍCULO")
                c.drawString(400, y, "PRECIO UNIT.")
                c.drawString(500, y, "VALOR TOTAL")
                c.line(50, y - 5, width - 50, y - 5)
                
                y -= 25
                c.setFont("Helvetica", 10)
                for item in cart_items:
                    c.drawString(50, y, str(item['quantity']))
                    c.drawString(130, y, str(item['name'])[:40])
                    c.drawString(400, y, f"${item['unit_price']:.2f}")
                    c.drawString(500, y, f"${item['subtotal']:.2f}")
                    y -= 20
                    
                c.line(50, y, width - 50, y)
                
                # Totales Footer (Desglose Final)
                y -= 30
                c.setFont("Helvetica-Bold", 11)
                c.drawString(380, y, "MONTO NETO:")
                c.drawString(500, y, f"${subtotal:.2f}")
                
                if discount > 0:
                    y -= 20
                    c.drawString(380, y, "DESCUENTOS:")
                    c.drawString(500, y, f"-${discount:.2f}")
                    
                y -= 20
                c.drawString(380, y, f"IVA ({config.iva_rate}%):")
                c.drawString(500, y, f"${iva:.2f}")
                
                y -= 30
                c.setFont("Helvetica-Bold", 14)
                c.drawString(380, y, "TOTAL FACTURA:")
                c.drawString(500, y, f"${sale.total_amount:.2f}")
                
                # Sello pago
                y -= 40
                c.setFont("Helvetica", 10)
                c.drawString(380, y, f"Método de Pago: {sale.payment_method}")
                
                c.save()
                return filename
            except ImportError:
                return "ERROR: Librería 'reportlab' no instalada. No se pudo generar PDF."
            except Exception as e:
                import traceback
                return f"ERROR pdf: {str(e)}\n\n{traceback.format_exc()}"
        else:
            # ====== MODULO DE IMPRESION TICKETERA TERMICA 80MM ======
            filename = f"ticket_venta_{sale.id}.txt"
            with open(filename, "w", encoding="utf-8") as f:
                f.write("========================================\n")
                f.write(f"{config.name.upper():^40}\n")
                f.write(f"RUT: {config.rut:^40}\n")
                f.write(f"{config.address:^40}\n")
                f.write(f"Tel: {config.phone:^40}\n")
                f.write("========================================\n")
                f.write(f"{doc_type.upper()} Nro: {sale.id}\n")
                f.write(f"Fecha: {sale.timestamp.strftime('%d/%m/%Y %H:%M:%S')}\n")
                
                if sale.customer:
                    f.write(f"Cliente: {sale.customer.name}\n")
                    if sale.customer.document_id:
                        f.write(f"RUT/DNI: {sale.customer.document_id}\n")
                else:
                    f.write("Cliente: Consumidor Final\n")
                    
                if getattr(sale, 'user', None):
                    f.write(f"Cajero: {sale.user.name}\n")
                    
                f.write("----------------------------------------\n")
                f.write(f"{'CANT':<5} | {'PRODUCTO':<18} | {'SUBTOTAL':>10}\n")
                f.write("----------------------------------------\n")
                
                for item in cart_items:
                    f.write(f"{item['quantity']:<5} | {item['name'][:18]:<18} | ${item['subtotal']:>9.2f}\n")
                    
                f.write("----------------------------------------\n")
                f.write(f"{'SUBTOTAL BRUTO':<28} ${subtotal:>9.2f}\n")
                
                if discount > 0:
                    f.write(f"{'DESCUENTOS':<28}-${discount:>9.2f}\n")
                    
                if iva > 0:
                    f.write(f"{f'IMPTO. IVA ({config.iva_rate}%)':<28} ${iva:>9.2f}\n")
                
                f.write("----------------------------------------\n")
                f.write(f"{'TOTAL A PAGAR:':<28} ${sale.total_amount:>9.2f}\n")
                f.write(f"{'METODO DE PAGO:':<28} {sale.payment_method:>9}\n")
                f.write("========================================\n")
                f.write("         ¡GRACIAS POR SU COMPRA!        \n")
                f.write("========================================\n")
            return filename
