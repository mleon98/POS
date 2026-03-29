import os
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QGroupBox, QInputDialog, QAbstractItemView
)
from PySide6.QtCore import Qt
from sqlmodel import Session
from models.engine import engine
from services.inventory_service import InventoryService
from services.purchase_service import PurchaseService
from services.receipt_service import ReceiptService
from ui.supplier_ui import SupplierDialog
from ui.product_search_ui import ProductSearchDialog

class PurchaseDialog(QDialog):
    def __init__(self, current_user, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ingreso de Mercadería (Compras)")
        self.resize(1000, 600)

        self.session = Session(engine)
        self.inventory_service = InventoryService(self.session)
        self.purchase_service = PurchaseService(self.session)
        
        self.current_user = current_user
        self.current_supplier_id = None
        self.current_supplier_name = "Sin Proveedor"
        self.cart_items = []
        self.current_total = 0.0

        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # --- Header ---
        header_layout = QHBoxLayout()
        header_layout.setSpacing(15)

        self.doc_selector = QComboBox()
        self.doc_selector.addItems(["Factura de Compra", "Guía de Despacho", "Recibo Interno"])
        self.doc_selector.setStyleSheet("padding: 8px; font-size: 14px;")
        header_layout.addWidget(self.doc_selector)

        self.doc_number_input = QLineEdit()
        self.doc_number_input.setPlaceholderText("Nº de Documento (Opcional)")
        self.doc_number_input.setStyleSheet("padding: 8px; font-size: 14px;")
        header_layout.addWidget(self.doc_number_input)

        self.supplier_label = QLabel(f"🏢 Proveedor: {self.current_supplier_name}")
        self.supplier_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #2C3E50;")
        header_layout.addWidget(self.supplier_label)

        btn_supplier = QPushButton("🔎 Buscar Proveedor")
        btn_supplier.setStyleSheet("background-color: #8e44ad; color: white; padding: 8px; font-weight: bold; border-radius: 4px;")
        btn_supplier.clicked.connect(self.open_supplier_dialog)
        header_layout.addWidget(btn_supplier)

        header_layout.addStretch()
        main_layout.addLayout(header_layout)

        # --- Buscador de Productos ---
        search_layout = QHBoxLayout()
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("🔍 Escanea o ingresa código del producto a ingresar...")
        self.barcode_input.setStyleSheet("padding: 12px; font-size: 16px; border: 2px solid #bdc3c7; border-radius: 5px;")
        self.barcode_input.returnPressed.connect(self.add_product)
        search_layout.addWidget(self.barcode_input)
        
        self.btn_search = QPushButton("🔎 Buscar")
        self.btn_search.setStyleSheet("background-color: #f39c12; color: white; padding: 12px; font-weight: bold; border-radius: 4px;")
        self.btn_search.clicked.connect(self.open_product_search_dialog)
        search_layout.addWidget(self.btn_search)
        
        btn_add = QPushButton("Agregar")
        btn_add.setStyleSheet("background-color: #3498db; color: white; padding: 12px; font-weight: bold; border-radius: 4px;")
        btn_add.clicked.connect(self.add_product)
        search_layout.addWidget(btn_add)
        
        main_layout.addLayout(search_layout)

        # --- Tabla de Detalles ---
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Producto", "Cant. Recibida", "Costo Unit.", "Subtotal", "Quitar"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("QTableWidget { font-size: 14px; }")
        main_layout.addWidget(self.table)

        # --- Totales y Procesar ---
        bottom_layout = QHBoxLayout()
        
        self.total_label = QLabel("Total Ingreso: $ 0.00")
        self.total_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #c0392b;")
        bottom_layout.addWidget(self.total_label)
        
        bottom_layout.addStretch()

        btn_process = QPushButton("📦 PROCESAR INGRESO Y SUMAR STOCK")
        btn_process.setStyleSheet("background-color: #27ae60; color: white; padding: 15px 30px; font-size: 16px; font-weight: bold; border-radius: 5px;")
        btn_process.clicked.connect(self.process_purchase)
        bottom_layout.addWidget(btn_process)

        main_layout.addLayout(bottom_layout)

    def open_supplier_dialog(self):
        dialog = SupplierDialog(self)
        if dialog.exec():
            if dialog.selected_supplier_id:
                self.current_supplier_id = dialog.selected_supplier_id
                self.current_supplier_name = dialog.selected_supplier_name
                self.supplier_label.setText(f"🏢 Proveedor: {self.current_supplier_name}")

    def open_product_search_dialog(self):
        dialog = ProductSearchDialog(self)
        if dialog.exec():
            product = dialog.selected_product
            if product:
                self.barcode_input.setText(product.barcode)
                self.add_product()

    def add_product(self):
        barcode = self.barcode_input.text().strip()
        if not barcode: return

        product = self.inventory_service.get_product_by_barcode(barcode)
        if not product:
            QMessageBox.warning(self, "Error", f"Producto '{barcode}' no localizado en el inventario.")
            self.barcode_input.selectAll()
            return

        qty, ok = QInputDialog.getDouble(
            self, "Cantidad", 
            f"Producto: {product.name}\n¿Cuántas unidades ingresan al inventario?",
            1.0, 0.1, 99999, 2
        )
        if not ok or qty <= 0:
            self.barcode_input.selectAll()
            return
            
        cost, ok = QInputDialog.getDouble(
            self, "Costo Unitario", 
            f"¿Cuál es el costo de compra unitario (Neto o Bruto según elijas)?\n(El precio de venta se actualizará automáticamente)",
            product.price * 0.7, 0, 9999999, 2
        )
        if not ok:
            return

        self.cart_items.append({
            "product_id": product.id,
            "name": product.name,
            "quantity": qty,
            "unit_cost": cost,
            "subtotal": qty * cost
        })

        self.update_table()
        self.barcode_input.clear()
        self.barcode_input.setFocus()

    def remove_item(self, row):
        if 0 <= row < len(self.cart_items):
            self.cart_items.pop(row)
            self.update_table()

    def update_table(self):
        self.table.setRowCount(0)
        total = 0.0

        for row, item in enumerate(self.cart_items):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(item["name"]))
            
            qty_item = QTableWidgetItem(f"{item['quantity']:g}")
            qty_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 1, qty_item)
            
            cost_item = QTableWidgetItem(f"${item['unit_cost']:.2f}")
            cost_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(row, 2, cost_item)
            
            sub_item = QTableWidgetItem(f"${item['subtotal']:.2f}")
            sub_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(row, 3, sub_item)
            
            btn_del = QPushButton("❌")
            btn_del.setStyleSheet("color: red; border: none; font-weight: bold;")
            btn_del.clicked.connect(lambda checked, r=row: self.remove_item(r))
            self.table.setCellWidget(row, 4, btn_del)
            
            total += item["subtotal"]

        self.current_total = total
        self.total_label.setText(f"Total Ingreso: $ {total:.2f}")

    def process_purchase(self):
        if not self.cart_items:
            QMessageBox.warning(self, "Tabla Vacía", "Debes ingresar al menos un producto.")
            return
        if not self.current_supplier_id:
            QMessageBox.warning(self, "Sin Proveedor", "Debes seleccionar el proveedor al que le compraste.")
            return

        doc_type = self.doc_selector.currentText()
        doc_number = self.doc_number_input.text().strip()

        reply = QMessageBox.question(
            self, "Confirmar Ingreso", 
            f"¿Estás seguro de procesar esta {doc_type} por ${self.current_total:.2f}?\n\nEsto sumará el stock al inventario y actualizará los precios de venta.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            try:
                purchase = self.purchase_service.process_purchase(
                    self.cart_items, 
                    self.current_supplier_id, 
                    self.current_user.id, 
                    doc_type, 
                    doc_number
                )
                
                # Opcional: Generar Ticket PDF de la Compra
                # Podemos reutilizar la plantilla de reportlab o hacer algo simple
                try:
                    # Inyectamos el Sale falso para que la clase ReceiptService lo imprima
                    # O creamos un metodo generate_purchase_receipt. Haremos un hack limpio:
                    from services.receipt_service import ReceiptService
                    
                    # Como nos pidieron el PDF ticket, vamos a crear el archivo:
                    pdf_path = f"Comprobante_Ingreso_{purchase.id}.pdf"
                    from reportlab.lib.pagesizes import letter
                    from reportlab.pdfgen import canvas
                    c = canvas.Canvas(pdf_path, pagesize=letter)
                    c.setFont("Helvetica-Bold", 16)
                    c.drawString(50, 750, "COMPROBANTE DE INGRESO / COMPRA")
                    c.setFont("Helvetica", 12)
                    c.drawString(50, 720, f"ID de Registro: {purchase.id}")
                    c.drawString(50, 700, f"Fecha: {purchase.timestamp.strftime('%d/%m/%Y %H:%M')}")
                    c.drawString(50, 680, f"Proveedor: {purchase.supplier.name if purchase.supplier else 'N/A'}")
                    c.drawString(50, 660, f"Documento: {doc_type} N {doc_number}")
                    c.drawString(50, 640, f"Usuario: {purchase.user.name if purchase.user else 'N/A'}")
                    
                    y = 600
                    c.setFont("Helvetica-Bold", 10)
                    c.drawString(50, y, "CANT")
                    c.drawString(100, y, "PRODUCTO")
                    c.drawString(400, y, "COSTO U.")
                    c.drawString(500, y, "SUBTOTAL")
                    c.line(50, y-5, 550, y-5)
                    y -= 25
                    c.setFont("Helvetica", 10)
                    for item in self.cart_items:
                        c.drawString(50, y, str(item['quantity']))
                        c.drawString(100, y, str(item['name'])[:40])
                        c.drawString(400, y, f"${item['unit_cost']:.2f}")
                        c.drawString(500, y, f"${item['subtotal']:.2f}")
                        y -= 20
                        
                    c.line(50, y, 550, y)
                    y -= 30
                    c.setFont("Helvetica-Bold", 12)
                    c.drawString(400, y, "TOTAL COMPRA:")
                    c.drawString(500, y, f"${self.current_total:.2f}")
                    c.save()
                    
                    QMessageBox.information(self, "Éxito", f"Ingreso guardado correctamente.\nStock y precios actualizados.\n\nComprobante guardado en:\n{os.path.abspath(pdf_path)}")
                except Exception as e:
                    QMessageBox.warning(self, "Aviso", f"El ingreso se grabó bien en la BD, pero hubo un problema al generar el PDF:\n{str(e)}")

                self.accept()
            except Exception as e:
                import traceback
                QMessageBox.critical(self, "Error Interno", f"Ocurrió un problema: {str(e)}\n{traceback.format_exc()}")

    def closeEvent(self, event):
        self.session.close()
        event.accept()
