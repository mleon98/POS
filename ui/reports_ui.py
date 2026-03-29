import os
from datetime import datetime
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QDateEdit, QMessageBox, QWidget
)
from PySide6.QtCore import Qt, QDate
from sqlmodel import Session, select
from models.engine import engine
from models.schema import Sale
from services.receipt_service import ReceiptService
from services.settings_service import SettingsService

class ReportsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Auditoría y Reimpresión de Documentos Oficiales")
        self.resize(900, 600)
        
        self.session = Session(engine)
        self.setup_ui()
        self.load_sales_for_date()

    def setup_ui(self):
        self.setStyleSheet("""
            QDialog { background-color: #F8F9FA; } 
            QTableWidget { background-color: #FFFFFF; border: 1px solid #DCE1E6; selection-background-color: #EBF5FB; selection-color: #2C3E50;}
            QLabel { color: #34495E; font-size: 14px; }
        """)
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        
        # Header Controls
        header_layout = QHBoxLayout()
        header_layout.addWidget(QLabel("<b>Fecha de Selección:</b>"))
        
        self.date_picker = QDateEdit()
        self.date_picker.setCalendarPopup(True)
        self.date_picker.setDate(QDate.currentDate())
        self.date_picker.dateChanged.connect(self.load_sales_for_date)
        self.date_picker.setStyleSheet("padding: 10px; font-size: 15px; border-radius: 6px; border: 1px solid #BDC3C7;")
        header_layout.addWidget(self.date_picker)
        
        header_layout.addStretch()
        
        self.metrics_lbl = QLabel("Monto Diario: $ 0.00")
        self.metrics_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #27AE60; background-color: #EAFDF1; padding: 10px; border-radius: 6px;")
        header_layout.addWidget(self.metrics_lbl)
        
        layout.addLayout(header_layout)
        
        # Tabs Centrales
        from PySide6.QtWidgets import QTabWidget
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("QTabWidget::pane { border: 1px solid #DCE1E6; border-radius: 6px; } QTabBar::tab { background: #E4E7EB; border: 1px solid #DCE1E6; padding: 10px 20px; border-top-left-radius: 6px; border-top-right-radius: 6px; font-weight: bold; color: #34495E; } QTabBar::tab:selected { background: #FFFFFF; border-bottom-color: #FFFFFF; color: #2980B9; }")
        
        # Tab Ventas
        self.sales_tab = QWidget()
        sales_layout = QVBoxLayout(self.sales_tab)
        sales_layout.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Registro ID", "Hora Emisión", "Receptor", "Tipo de Doc.", "Total", "Copia Oficial"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setDefaultSectionSize(50)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        sales_layout.addWidget(self.table)
        
        self.tabs.addTab(self.sales_tab, "📦 Histórico Ventas")
        
        # Tab Compras
        self.purchases_tab = QWidget()
        purchases_layout = QVBoxLayout(self.purchases_tab)
        purchases_layout.setContentsMargins(0, 0, 0, 0)
        self.purchases_table = QTableWidget(0, 6)
        self.purchases_table.setHorizontalHeaderLabels(["Ingreso ID", "Hora Ingreso", "Proveedor", "Doc. Proveedor", "Costo Facturado", "Detalle Interno"])
        self.purchases_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.purchases_table.verticalHeader().setDefaultSectionSize(50)
        self.purchases_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.purchases_table.setSelectionMode(QTableWidget.SingleSelection)
        purchases_layout.addWidget(self.purchases_table)
        
        self.tabs.addTab(self.purchases_tab, "🛒 Recepción Gastos / Compras")
        
        layout.addWidget(self.tabs)
        
    def load_sales_for_date(self):
        target_date = self.date_picker.date().toPython()
        sales = self.session.exec(select(Sale)).all()
        day_sales = [s for s in sales if s.timestamp.date() == target_date]
        
        self.table.setRowCount(0)
        total_monto = 0.0
        
        for row, sale in enumerate(day_sales):
            self.table.insertRow(row)
            
            nro_item = QTableWidgetItem(f"Ref #{sale.id}")
            nro_item.setTextAlignment(Qt.AlignCenter)
            hora_item = QTableWidgetItem(sale.timestamp.strftime("%H:%M:%S"))
            hora_item.setTextAlignment(Qt.AlignCenter)
            
            c_name = sale.customer.name if sale.customer else "C. Final Anonimo"
            cliente_item = QTableWidgetItem(c_name)
            
            doc_item = QTableWidgetItem(sale.document_type)
            doc_item.setTextAlignment(Qt.AlignCenter)
            
            total_item = QTableWidgetItem(f"${sale.total_amount:.2f}")
            total_item.setTextAlignment(Qt.AlignCenter)
            
            self.table.setItem(row, 0, nro_item)
            self.table.setItem(row, 1, hora_item)
            self.table.setItem(row, 2, cliente_item)
            self.table.setItem(row, 3, doc_item)
            self.table.setItem(row, 4, total_item)
            
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(10, 5, 10, 5)
            btn_layout.setSpacing(10)
            
            reprint_bol_btn = QPushButton("🖨 Emitir Copia Idéntica")
            reprint_bol_btn.setStyleSheet("background-color: #34495E; color: white; border-radius: 4px; padding: 6px; font-weight: bold;")
            reprint_bol_btn.setCursor(Qt.PointingHandCursor)
            reprint_bol_btn.clicked.connect(lambda checked, s_id=sale.id: self.reprint_ticket(s_id))
            
            btn_layout.addWidget(reprint_bol_btn)
            self.table.setCellWidget(row, 5, btn_widget)
            total_monto += sale.total_amount

        # --- Cargar Compras ---
        from models.schema import Purchase
        purchases = self.session.exec(select(Purchase)).all()
        day_purchases = [p for p in purchases if p.timestamp.date() == target_date]
        
        self.purchases_table.setRowCount(0)
        total_compras = 0.0
        
        for row, pur in enumerate(day_purchases):
            self.purchases_table.insertRow(row)
            
            nro_item = QTableWidgetItem(f"Ingr #{pur.id}")
            nro_item.setTextAlignment(Qt.AlignCenter)
            hora_item = QTableWidgetItem(pur.timestamp.strftime("%H:%M:%S"))
            hora_item.setTextAlignment(Qt.AlignCenter)
            
            s_name = pur.supplier.name if pur.supplier else "S/N Proveedor"
            prov_item = QTableWidgetItem(s_name)
            
            doc_item = QTableWidgetItem(f"{pur.document_type} {pur.document_number}")
            doc_item.setTextAlignment(Qt.AlignCenter)
            
            total_item = QTableWidgetItem(f"${pur.total_amount:.2f}")
            total_item.setTextAlignment(Qt.AlignCenter)
            
            self.purchases_table.setItem(row, 0, nro_item)
            self.purchases_table.setItem(row, 1, hora_item)
            self.purchases_table.setItem(row, 2, prov_item)
            self.purchases_table.setItem(row, 3, doc_item)
            self.purchases_table.setItem(row, 4, total_item)
            
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(10, 5, 10, 5)
            
            reprint_btn = QPushButton("🖨 Ver Ingreso")
            reprint_btn.setStyleSheet("background-color: #8E44AD; color: white; border-radius: 4px; padding: 6px; font-weight: bold;")
            reprint_btn.setCursor(Qt.PointingHandCursor)
            reprint_btn.clicked.connect(lambda checked, p_id=pur.id: self.reprint_purchase(p_id))
            
            btn_layout.addWidget(reprint_btn)
            self.purchases_table.setCellWidget(row, 5, btn_widget)
            total_compras += pur.total_amount
            
        self.metrics_lbl.setText(f"Ingresos: $ {total_monto:.2f} (Vtas) | Gastos: $ {total_compras:.2f} (Cmp) | Docs: {len(day_sales)+len(day_purchases)}")

    def reprint_ticket(self, sale_id):
        sale = self.session.get(Sale, sale_id)
        if not sale:
            return
            
        cart_items = []
        subtotal_neto = 0.0
        
        # Rehidratamos los items relacionados desde SQLite
        for item in sale.items:
            self.session.refresh(item)
            
            item_name = item.product.name if item.product else f"SKU Recuperado {item.product_id}"
            
            cart_items.append({
                "quantity": item.quantity,
                "name": item_name,
                "unit_price": item.unit_price,
                "subtotal": item.subtotal
            })
            subtotal_neto += item.subtotal
            
        # Refrescamos la Configuración Matemática Actual
        config = SettingsService(self.session).get_config()
        iva_rate_db = config.iva_rate / 100.0
        
        # El doc_type original
        doc_type = sale.document_type
        
        # Ingeniería Inversa Matemática
        if "factura" in doc_type.lower() or "afecta" in doc_type.lower():
            taxable_aprox = sale.total_amount / (1 + iva_rate_db)
            discount = subtotal_neto - taxable_aprox
            iva = taxable_aprox * iva_rate_db
        else:
            taxable_aprox = sale.total_amount
            discount = subtotal_neto - taxable_aprox
            iva = 0.0
            
        if discount < 0.02:
            discount = 0.0
            
        try:
            path = ReceiptService.generate_txt_receipt(
                sale=sale,
                cart_items=cart_items,
                doc_type=f"COPIA HISTORICA | {doc_type.upper()}",
                subtotal=subtotal_neto,
                iva=iva,
                discount=discount
            )
            QMessageBox.information(self, "Extracción Lograda", f"Documento exacto recuperado desde la BD y generado en:\n\n{os.path.abspath(path)}")
        except Exception as e:
            QMessageBox.critical(self, "Rotura de Enlace", f"Fallo al invocar el driver PDF/Impresión:\n{str(e)}")

    def reprint_purchase(self, purchase_id):
        from models.schema import Purchase
        pur = self.session.get(Purchase, purchase_id)
        if not pur:
            return
            
        QMessageBox.information(self, "Ver Ingreso", f"Compra #{pur.id}\nProveedor: {pur.supplier.name if pur.supplier else 'N/A'}\nFecha: {pur.timestamp.strftime('%Y-%m-%d %H:%M')}\nTotal: ${pur.total_amount:.2f}\nDocumento: {pur.document_type} {pur.document_number}\n\nNota: La funcionalidad de re-generar el PDF histórico está en desarrollo.")

    def closeEvent(self, event):
        self.session.close()
        event.accept()
