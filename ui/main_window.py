import sys
import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QTableWidget, QTableWidgetItem,
    QPushButton, QHeaderView, QMessageBox, QInputDialog, QFrame, QAbstractItemView, QComboBox
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from sqlmodel import Session
from models.engine import engine
from models.schema import Product
from services.inventory_service import InventoryService
from services.pos_service import PosService
from services.receipt_service import ReceiptService
from ui.customer_ui import CustomerDialog
from ui.product_ui import ProductDialog
from ui.user_ui import UserDialog
from ui.checkout_ui import CheckoutDialog
from ui.cash_ui import CashOptionsDialog
from ui.settings_ui import SettingsDialog
from services.settings_service import SettingsService
from ui.reports_ui import ReportsDialog
from ui.purchase_ui import PurchaseDialog
from ui.product_search_ui import ProductSearchDialog

MODERN_QSS = """
/* Reset y fondo general */
QWidget {
    background-color: #F0F2F5;
    font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    color: #2C3E50;
}

/* Tarjetas / Paneles Blancos */
QFrame#CardPanel {
    background-color: #FFFFFF;
    border-radius: 8px;
    border: 1px solid #E4E7EB;
}

QLabel {
    background-color: transparent;
}
QLabel#TitleLabel {
    font-size: 16px;
    color: #7F8C8D;
    font-weight: bold;
    letter-spacing: 1px;
}
QLabel#TotalLabel {
    font-size: 55px;
    color: #27AE60;
    font-weight: bold;
}
QLabel#InfoLabel {
    font-size: 16px;
    color: #34495E;
    font-weight: bold;
}

/* Desglose Financiero */
QLabel#BreakdownLbl {
    font-size: 16px;
    color: #7F8C8D;
    font-weight: bold;
}
QLabel#BreakdownValue {
    font-size: 16px;
    font-weight: bold;
    color: #2C3E50;
}

/* Selector Documento Tributario */
QComboBox#DocSelector {
    border: 1px solid #DCE1E6;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 15px;
    font-weight: bold;
    color: #34495E;
    background-color: #FFFFFF;
}
QComboBox#DocSelector:hover {
    border: 1px solid #BDC3C7;
}

/* Buscador Principal */
QLineEdit#SearchInput {
    background-color: #FFFFFF;
    border: 2px solid #DCE1E6;
    border-radius: 6px;
    padding: 10px 14px;
    font-size: 16px;
    color: #2C3E50;
}
QLineEdit#SearchInput:focus {
    border: 2px solid #3498DB;
    background-color: #FAFCFF;
}

/* Botones Secundarios Neutros (Cabecera) */
QPushButton#HeaderBtn {
    background-color: #FFFFFF;
    color: #34495E;
    border: 1px solid #DCE1E6;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 13px;
    font-weight: bold;
}
QPushButton#HeaderBtn:hover {
    background-color: #F8F9FA;
    border: 1px solid #BDC3C7;
}
QPushButton#HeaderBtn:pressed {
    background-color: #E4E7EB;
}

/* Call To Action - Botón Principal (Cobrar) */
QPushButton#CheckoutBtn {
    background-color: #27AE60;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 20px;
    font-size: 24px;
    font-weight: bold;
}
QPushButton#CheckoutBtn:hover {
    background-color: #2ECC71;
}
QPushButton#CheckoutBtn:pressed {
    background-color: #219653;
}

/* Botones Inferiores Compactos (Acciones del Carrito) */
QPushButton#ModifyBtn {
    background-color: #95A5A6;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 10px 14px;
    font-size: 14px;
    font-weight: bold;
}
QPushButton#ModifyBtn:hover { background-color: #7F8C8D; }

QPushButton#RemoveBtn {
    background-color: #E74C3C;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 10px 14px;
    font-size: 14px;
    font-weight: bold;
}
QPushButton#RemoveBtn:hover { background-color: #E67E22; }

QPushButton#DiscountBtn {
    background-color: #5DADE2;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 10px 14px;
    font-size: 14px;
    font-weight: bold;
}
QPushButton#DiscountBtn:hover { background-color: #3498DB; }

QPushButton#HoldBtn {
    background-color: #F39C12;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 10px 14px;
    font-size: 14px;
    font-weight: bold;
}
QPushButton#HoldBtn:hover { background-color: #D68910; }

/* Diseño Limpio Minimalista de Tabla de Productos */
QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #E4E7EB;
    border-radius: 8px;
    gridline-color: transparent;
    font-size: 15px;
    color: #2C3E50;
    selection-background-color: #EBF5FB;
    selection-color: #2C3E50;
    outline: none;
}
QTableWidget::item {
    border-bottom: 1px solid #F0F2F5;
    padding: 5px;
}
QHeaderView::section {
    background-color: #F8F9FA;
    color: #7F8C8D;
    font-weight: bold;
    font-size: 13px;
    border: none;
    border-bottom: 2px solid #E4E7EB;
    padding: 10px;
}
"""

class MainWindow(QMainWindow):
    def __init__(self, current_user):
        super().__init__()
        self.setWindowTitle("Punto de Venta (POS) - Caja Principal")
        
        self.setWindowState(Qt.WindowMaximized)
        QTimer.singleShot(50, self.showMaximized)

        self.session = Session(engine)
        self.inventory_service = InventoryService(self.session)
        self.pos_service = PosService(self.session)

        self.current_user = current_user
        self.cart_items = []
        self.suspended_cart = []
        
        self.current_discount_amount = 0.0
        self.current_gran_total = 0.0
        
        self.current_customer_id = None
        self.current_customer_name = "Consumidor Final"

        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(MODERN_QSS)

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        # --- 1. HEADER (Barra Superior) ---
        header_layout = QHBoxLayout()
        header_layout.setSpacing(10)
        
        # Selector Tributario y Cliente
        self.doc_selector = QComboBox()
        self.doc_selector.setObjectName("DocSelector")
        self.doc_selector.addItems(["📝 Boleta Exenta", "📝 Boleta Afecta", "📄 Factura Electrónica"])
        self.doc_selector.currentIndexChanged.connect(lambda: self.update_cart_table())
        header_layout.addWidget(self.doc_selector)
        
        # Espacio Visual Pequeño
        header_layout.addSpacing(10)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        
        self.cashier_label = QLabel(f"👨‍💼 Cajas: {self.current_user.name}")
        self.cashier_label.setObjectName("InfoLabel")
        info_layout.addWidget(self.cashier_label)

        self.customer_label = QLabel(f"👤 Obj: {self.current_customer_name}")
        self.customer_label.setObjectName("InfoLabel")
        info_layout.addWidget(self.customer_label)
        
        header_layout.addLayout(info_layout)
        
        change_customer_btn = QPushButton("✎ Cambiar Cliente")
        change_customer_btn.setObjectName("HeaderBtn")
        change_customer_btn.clicked.connect(self.open_customer_dialog)
        header_layout.addWidget(change_customer_btn)
        
        header_layout.addStretch()

        if self.current_user.role == "Administrador":
            users_btn = QPushButton("🔑 Accesos")
            users_btn.setObjectName("HeaderBtn")
            users_btn.clicked.connect(self.open_user_dialog)
            header_layout.addWidget(users_btn)
            
            reports_btn = QPushButton("📊 Reportes Diarios")
            reports_btn.setObjectName("HeaderBtn")
            reports_btn.clicked.connect(self.open_reports_dialog)
            header_layout.addWidget(reports_btn)

            purchases_btn = QPushButton("🛒 Compras")
            purchases_btn.setObjectName("HeaderBtn")
            purchases_btn.clicked.connect(self.open_purchase_dialog)
            header_layout.addWidget(purchases_btn)
            
            config_btn = QPushButton("⚙ Empresa")
            config_btn.setObjectName("HeaderBtn")
            config_btn.clicked.connect(self.open_settings_dialog)
            header_layout.addWidget(config_btn)
        
        inventory_btn = QPushButton("📦 Inventario")
        inventory_btn.setObjectName("HeaderBtn")
        inventory_btn.clicked.connect(self.open_product_dialog)
        header_layout.addWidget(inventory_btn)
        
        cash_btn = QPushButton("💰 Caja Opciones")
        cash_btn.setObjectName("HeaderBtn")
        cash_btn.clicked.connect(self.open_cash_options)
        header_layout.addWidget(cash_btn)
        
        main_layout.addLayout(header_layout)

        # --- 2. SECCIÓN PRINCIPAL DE TRANSACCIÓN ---
        content_layout = QHBoxLayout()
        content_layout.setSpacing(25)
        main_layout.addLayout(content_layout, stretch=1)

        # PANEL IZQUIERDO
        left_layout = QVBoxLayout()
        left_layout.setSpacing(15)

        search_input_layout = QHBoxLayout()
        search_input_layout.setSpacing(5)
        
        self.barcode_input = QLineEdit()
        self.barcode_input.setObjectName("SearchInput")
        self.barcode_input.setPlaceholderText("🔍 Escanea o ingresa el código del producto...")
        self.barcode_input.returnPressed.connect(self.add_product_to_cart)
        search_input_layout.addWidget(self.barcode_input)
        
        self.btn_search_prod = QPushButton("🔎 Buscar Producto")
        self.btn_search_prod.setObjectName("HeaderBtn")
        self.btn_search_prod.setStyleSheet("padding: 10px; font-size: 14px;")
        self.btn_search_prod.setCursor(Qt.PointingHandCursor)
        self.btn_search_prod.clicked.connect(self.open_product_search_dialog)
        search_input_layout.addWidget(self.btn_search_prod)
        
        left_layout.addLayout(search_input_layout)

        self.cart_table = QTableWidget(0, 4)
        self.cart_table.setHorizontalHeaderLabels(["Producto", "Cant.", "Precio", "Subtotal"])
        self.cart_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setShowGrid(False) 
        self.cart_table.verticalHeader().setDefaultSectionSize(45) 
        self.cart_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.cart_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.cart_table.itemChanged.connect(self.on_cart_item_changed)
        
        del_shortcut = QShortcut(QKeySequence(Qt.Key_Delete), self.cart_table)
        del_shortcut.activated.connect(self.remove_cart_item)

        left_layout.addWidget(self.cart_table)

        # Botones de Modificación Avanzados
        cart_actions = QHBoxLayout()
        cart_actions.setSpacing(10)
        
        self.btn_hold = QPushButton("⏸ Suspender Venta")
        self.btn_hold.setObjectName("HoldBtn")
        self.btn_hold.clicked.connect(self.suspend_sale)
        cart_actions.addWidget(self.btn_hold)
        
        self.btn_discount = QPushButton("⭐ Descuento Gbl.")
        self.btn_discount.setObjectName("DiscountBtn")
        self.btn_discount.clicked.connect(self.apply_discount)
        cart_actions.addWidget(self.btn_discount)
        
        self.btn_modify_qty = QPushButton("✏ Edit/Cant")
        self.btn_modify_qty.setObjectName("ModifyBtn")
        self.btn_modify_qty.clicked.connect(self.modify_cart_item)
        cart_actions.addWidget(self.btn_modify_qty)
        
        self.btn_remove_item = QPushButton("🗑 Remover")
        self.btn_remove_item.setObjectName("RemoveBtn")
        self.btn_remove_item.clicked.connect(self.remove_cart_item)
        cart_actions.addWidget(self.btn_remove_item)
        
        cart_actions.addStretch() 
        left_layout.addLayout(cart_actions)

        content_layout.addLayout(left_layout, stretch=7)

        # --- 3. PANEL DERECHO (Tarjeta Exclusiva de Cobro) ---
        right_panel = QFrame()
        right_panel.setObjectName("CardPanel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(25, 30, 25, 30)
        right_layout.setSpacing(20)

        # Desglose Financiero (Subtotal, IVA, Descuento)
        breakdown_layout = QVBoxLayout()
        breakdown_layout.setSpacing(10)
        
        sub_layout = QHBoxLayout()
        sub_lbl = QLabel("Subtotal Bruto:")
        sub_lbl.setObjectName("BreakdownLbl")
        self.subtotal_val = QLabel("$ 0.00")
        self.subtotal_val.setObjectName("BreakdownValue")
        self.subtotal_val.setAlignment(Qt.AlignRight)
        sub_layout.addWidget(sub_lbl)
        sub_layout.addWidget(self.subtotal_val)
        breakdown_layout.addLayout(sub_layout)

        desc_layout = QHBoxLayout()
        desc_lbl = QLabel("Descuentos:")
        desc_lbl.setObjectName("BreakdownLbl")
        self.desc_val = QLabel("$ 0.00")
        self.desc_val.setObjectName("BreakdownValue")
        self.desc_val.setAlignment(Qt.AlignRight)
        self.desc_val.setStyleSheet("color: #E74C3C;") # Destacado en rojo/negativo visualmente
        desc_layout.addWidget(desc_lbl)
        desc_layout.addWidget(self.desc_val)
        breakdown_layout.addLayout(desc_layout)

        iva_layout = QHBoxLayout()
        iva_lbl = QLabel("Impto. IVA (19%):")
        iva_lbl.setObjectName("BreakdownLbl")
        self.iva_val = QLabel("$ 0.00")
        self.iva_val.setObjectName("BreakdownValue")
        self.iva_val.setAlignment(Qt.AlignRight)
        iva_layout.addWidget(iva_lbl)
        iva_layout.addWidget(self.iva_val)
        breakdown_layout.addLayout(iva_layout)
        
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("border: 1px solid #E4E7EB; margin-top: 10px; margin-bottom: 10px;")
        breakdown_layout.addWidget(line)
        
        right_layout.addLayout(breakdown_layout)

        # Totales
        total_title_label = QLabel("T O T A L")
        total_title_label.setObjectName("TitleLabel")
        total_title_label.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(total_title_label)

        self.total_label = QLabel("$ 0.00")
        self.total_label.setObjectName("TotalLabel")
        self.total_label.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(self.total_label)

        right_layout.addStretch()

        self.checkout_btn = QPushButton("COBRAR [F12]")
        self.checkout_btn.setObjectName("CheckoutBtn")
        self.checkout_btn.setCursor(Qt.PointingHandCursor)
        self.checkout_btn.clicked.connect(self.process_checkout)
        self.checkout_btn.setShortcut("F12")
        right_layout.addWidget(self.checkout_btn)

        content_layout.addWidget(right_panel, stretch=3)

    def open_customer_dialog(self):
        dialog = CustomerDialog(self)
        if dialog.exec():
            if dialog.selected_customer_id:
                self.current_customer_id = dialog.selected_customer_id
                self.current_customer_name = dialog.selected_customer_name
                self.customer_label.setText(f"👤 Cliente: {self.current_customer_name}")
                self.doc_selector.setCurrentIndex(1) # Si elige cliente formal, usualmente es Factura

    def open_product_dialog(self):
        dialog = ProductDialog(self.current_user, self)
        dialog.exec()

    def open_purchase_dialog(self):
        dialog = PurchaseDialog(self.current_user, self)
        dialog.exec()
        self.update_cart_table() # In case prices changed

    def open_user_dialog(self):
        dialog = UserDialog(self)
        dialog.exec()
        
    def open_cash_options(self):
        dialog = CashOptionsDialog(self.current_user, self)
        dialog.exec()

    def open_reports_dialog(self):
        dialog = ReportsDialog(self)
        dialog.exec()

    def open_settings_dialog(self):
        dialog = SettingsDialog(self)
        dialog.exec()
        self.update_cart_table() # Force IVA refresh
        
    def open_product_search_dialog(self):
        dialog = ProductSearchDialog(self)
        if dialog.exec():
            product = dialog.selected_product
            if product:
                self.barcode_input.setText(product.barcode)
                self.add_product_to_cart()
        
    def suspend_sale(self):
        if not self.cart_items:
             return
        reply = QMessageBox.question(self, "Suspender Operación", "¿Seguro que desea vaciar este carrito y dejarlo suspendido en espera?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.suspended_cart = self.cart_items.copy()
            self.cart_items.clear()
            self.current_discount_amount = 0.0
            self.update_cart_table()

    def apply_discount(self):
        desc, ok = QInputDialog.getDouble(
            self, "Descuento Global a la Factura", 
            "Ingrese el monto físico a descontar ($):", 
            self.current_discount_amount, 0, 999999, 2
        )
        if ok:
            self.current_discount_amount = desc
            self.update_cart_table()

    def add_product_to_cart(self):
        raw_input = self.barcode_input.text().strip()
        if not raw_input:
            return
            
        qty_to_add = 1.0
        barcode = raw_input
        
        # 1. Soporte Multiplicador de Cajero (Ej: 5*1001)
        if "*" in raw_input:
            parts = raw_input.split("*", 1)
            try:
                qty_to_add = float(parts[0])
                barcode = parts[1]
            except ValueError:
                pass

        product = self.inventory_service.get_product_by_barcode(barcode)
        if not product:
            QMessageBox.warning(self, "Error", f"Producto '{barcode}' no localizado.")
            self.barcode_input.selectAll()
            return
            
        # 2. Si escaneó manualmente sin el multiplicador, forzamos la pregunta con un QInputDialog limpio
        if "*" not in raw_input:
            qty_input, ok = QInputDialog.getDouble(
                self, "Asignar Cantidad", 
                f"Escaneado: {product.name}\n(Inventario disponible: {product.stock})\n\n¿Cuántas unidades registramos?", 
                1.0, 0.1, product.stock, 2
            )
            # Si presiona Cancelar o cierra, no hacemos nada
            if not ok or qty_input <= 0:
                self.barcode_input.selectAll()
                return
            qty_to_add = qty_input

        found = False
        for item in self.cart_items:
            if item["product_id"] == product.id:
                if item["quantity"] + qty_to_add > product.stock:
                    QMessageBox.warning(self, "Límite Excedido", f"Máximo en almacén: {product.stock}.")
                    self.barcode_input.selectAll()
                    return
                item["quantity"] += qty_to_add
                item["subtotal"] = item["quantity"] * item["unit_price"]
                found = True
                break
        
        if not found:
            if product.stock < qty_to_add:
                QMessageBox.warning(self, "Stock Insuficiente", f"Solo existen {product.stock} unidades fisicas.")
                self.barcode_input.selectAll()
                return

            self.cart_items.append({
                "product_id": product.id,
                "name": product.name,
                "quantity": qty_to_add,
                "unit_price": product.price,
                "subtotal": qty_to_add * product.price
            })

        self.update_cart_table()
        self.barcode_input.clear()

    def on_cart_item_changed(self, item):
        if item.column() == 1:
            row = item.row()
            if row >= len(self.cart_items):
                return
            
            try:
                new_qty = float(item.text())
            except ValueError:
                self.update_cart_table() 
                return
            
            if new_qty <= 0:
                self.update_cart_table() 
                return
                
            item_data = self.cart_items[row]
            product = self.session.get(Product, item_data["product_id"])
            
            if new_qty > product.stock:
                self.update_cart_table() 
                return
                
            item_data["quantity"] = new_qty
            item_data["subtotal"] = new_qty * item_data["unit_price"]
            self.update_cart_table()

    def modify_cart_item(self):
        selected = self.cart_table.selectedItems()
        if not selected:
            return
            
        row = selected[0].row()
        item_data = self.cart_items[row]
        
        product = self.session.get(Product, item_data["product_id"])
        
        new_qty, ok = QInputDialog.getDouble(
            self, "Ajustar", f"Cantidad permitida {product.stock}:", 
            float(item_data["quantity"]), 0.1, product.stock, 2
        )
        
        if ok and new_qty > 0:
            item_data["quantity"] = new_qty
            item_data["subtotal"] = new_qty * item_data["unit_price"]
            self.update_cart_table()

    def remove_cart_item(self):
        selected = self.cart_table.selectedItems()
        if not selected:
            return
            
        row = selected[0].row()
        reply = QMessageBox.question(self, "Descartar", f"Eliminar ítem?", QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.cart_items.pop(row)
            self.update_cart_table()

    def update_cart_table(self):
        self.cart_table.blockSignals(True)
        self.cart_table.setRowCount(0)
        
        base_sum = 0.0

        for row, item in enumerate(self.cart_items):
            self.cart_table.insertRow(row)
            
            name_item = QTableWidgetItem(item["name"])
            name_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled) 
            
            qty_item = QTableWidgetItem(f"{item['quantity']:g}")
            qty_item.setTextAlignment(Qt.AlignCenter)
            qty_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled | Qt.ItemIsEditable) 
            
            price_item = QTableWidgetItem(f"${item['unit_price']:.2f}")
            price_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            price_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled) 
            
            sub_item = QTableWidgetItem(f"${item['subtotal']:.2f}")
            sub_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            sub_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled) 

            self.cart_table.setItem(row, 0, name_item)
            self.cart_table.setItem(row, 1, qty_item)
            self.cart_table.setItem(row, 2, price_item)
            self.cart_table.setItem(row, 3, sub_item)
            
            base_sum += item["subtotal"]

        # Matematica del Desglose Financiero y de Impuestos
        subtotal = base_sum
        
        # Eliminar descuentos residuales si el carrito quedó vacío
        if not self.cart_items:
            self.current_discount_amount = 0.0
            
        # Validar que el descuento aplicado no sea matemáticamente mayor que todo lo comprado
        if self.current_discount_amount > subtotal:
            self.current_discount_amount = subtotal
            
        discount = self.current_discount_amount
        taxable_base = max(0.0, subtotal - discount) # Base imponible nunca puede ser negativa
        
        # Consultamos la tasa de IVA dinámica a la DB global Empresa
        config = SettingsService(self.session).get_config()
        iva_rate_db = config.iva_rate / 100.0

        # Lógica Tributaria de Documentos Modernizada
        doc_str = self.doc_selector.currentText()
        if "Exenta" in doc_str:
            iva = 0.0 # Exenta, sin IVA
        else:
            iva = taxable_base * iva_rate_db # Afecta y Facturas aplican porcentaje DB
            
        gran_total = taxable_base + iva
        
        # Guardamos en la clase para el ticket printer
        self.current_subtotal = subtotal
        self.current_iva = iva
        self.current_gran_total = gran_total

        self.subtotal_val.setText(f"$ {subtotal:.2f}")
        self.desc_val.setText(f"-$ {discount:.2f}" if discount > 0 else "$ 0.00")
        self.iva_val.setText(f"$ {iva:.2f}")
        self.total_label.setText(f"$ {gran_total:.2f}")
        
        self.cart_table.blockSignals(False)

    def process_checkout(self):
        if not self.cart_items:
            QMessageBox.warning(self, "Carrito Vacío", "No hay productos anexados para cobrar.")
            return

        # Modal Dialog Check-out Inyectado
        dialog = CheckoutDialog(total_amount=self.current_gran_total, parent=self)
        if dialog.exec():
            payment_method = dialog.selected_method
            try:
                doc_str = self.doc_selector.currentText()
                if "Factura" in doc_str:
                    clean_doc_type = "Factura Electrónica"
                elif "Afecta" in doc_str:
                    clean_doc_type = "Boleta Afecta"
                else:
                    clean_doc_type = "Boleta Exenta"
                    
                sale = self.pos_service.process_checkout(
                    self.cart_items, 
                    payment_method, 
                    customer_id=self.current_customer_id, 
                    user_id=self.current_user.id,
                    document_type=clean_doc_type
                )
                
                # Como el gran total interno está influenciado por IVA externo y descuentos globales,
                # se actualiza el objeto antes del volcado txt.
                sale.total_amount = self.current_gran_total
                self.session.add(sale)
                self.session.commit()
                
                ticket_path = ReceiptService.generate_txt_receipt(
                    sale, self.cart_items, 
                    doc_type=clean_doc_type, 
                    subtotal=self.current_subtotal, 
                    iva=self.current_iva, 
                    discount=self.current_discount_amount
                )
                
                if "ERROR" in ticket_path:
                    QMessageBox.warning(self, "Aviso de Reporte", f"La venta se grabó correctamente en BD, pero ocurrió un problema al generar el archivo físico:\n\n{ticket_path}")
                else:
                    QMessageBox.information(
                        self, 
                        "TRANSACCIÓN CERRADA ✅", 
                        f"Pagado mediante {payment_method}.\n\nDocumento físico guardado exitosamente en:\n{os.path.abspath(ticket_path)}"
                    )
                
                # Clean State Check Out
                self.cart_items.clear()
                self.current_discount_amount = 0.0
                self.doc_selector.setCurrentIndex(0)
                
                self.current_customer_id = None
                self.current_customer_name = "Consumidor Final"
                self.customer_label.setText(f"👤 Cliente: {self.current_customer_name}")
                
                self.update_cart_table()
                self.barcode_input.setFocus()
                
            except Exception as e:
                QMessageBox.critical(self, "Falla Interna", f"Excepción de I/O en Base de Datos:\n{str(e)}")

    def closeEvent(self, event):
        reply = QMessageBox.question(
            self, 
            "Confirmación de Salida", 
            "¿Está seguro de que desea cerrar el sistema?", 
            QMessageBox.Yes | QMessageBox.No, 
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.session.close()
            event.accept()
        else:
            event.ignore()
