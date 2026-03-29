from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QDoubleSpinBox, QSpinBox, QGroupBox, QFormLayout
)
from PySide6.QtCore import Qt
from sqlmodel import Session, select
from models.engine import engine
from models.schema import Product

class ProductDialog(QDialog):
    def __init__(self, current_user, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Inventario: Gestión de Productos")
        self.resize(1000, 600)
        
        self.current_user = current_user
        
        self.session = Session(engine)
        self.editing_barcode = None
        
        self.setup_ui()
        self.load_products()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(20)
        
        # --- Panel Izquierdo (Formulario) ---
        left_panel = QGroupBox("Ficha del Producto")
        left_panel.setStyleSheet("QGroupBox { font-size: 16px; font-weight: bold; border: 1px solid #ccc; border-radius: 5px; margin-top: 10px; } QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }")
        
        left_layout = QVBoxLayout(left_panel)
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignRight)
        form_layout.setSpacing(10)
        
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("Ej. 1045")
        self.barcode_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Código de Barras:", self.barcode_input)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej. Leche 1L")
        self.name_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Nombre del Producto:", self.name_input)
        
        self.category_input = QLineEdit()
        self.category_input.setPlaceholderText("Lácteos")
        self.category_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Categoría:", self.category_input)
        
        self.price_input = QDoubleSpinBox()
        self.price_input.setMaximum(999999.99)
        self.price_input.setDecimals(2)
        self.price_input.setPrefix("$ ")
        self.price_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Precio Unitario:", self.price_input)
        
        self.stock_input = QSpinBox()
        self.stock_input.setMaximum(999999)
        self.stock_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Stock Disponible:", self.stock_input)
        
        left_layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Guardar / Modificar")
        self.save_btn.setStyleSheet("background-color: #2980b9; color: white; padding: 12px; font-weight: bold; border-radius: 4px;")
        self.save_btn.clicked.connect(self.save_product)
        btn_layout.addWidget(self.save_btn)
        
        self.clear_btn = QPushButton("Nuevo (Limpiar)")
        self.clear_btn.setStyleSheet("padding: 12px; border-radius: 4px;")
        self.clear_btn.clicked.connect(self.clear_form)
        btn_layout.addWidget(self.clear_btn)
        
        left_layout.addLayout(btn_layout)
        left_layout.addStretch()
        
        layout.addWidget(left_panel, stretch=1)
        
        # --- Panel Derecho (Tabla) ---
        right_panel = QGroupBox("Base de Datos Inventario")
        right_panel.setStyleSheet("QGroupBox { font-size: 16px; font-weight: bold; border: 1px solid #ccc; border-radius: 5px; margin-top: 10px; } QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }")
        
        right_layout = QVBoxLayout(right_panel)
        
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Código", "Nombre", "Categoría", "Precio", "Stock"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        # CONEXIÓN EVENTO SELECT
        self.table.itemSelectionChanged.connect(self.populate_form)
        
        right_layout.addWidget(self.table)
        
        action_layout = QHBoxLayout()
        self.delete_btn = QPushButton("🗑 Eliminar Seleccionado")
        self.delete_btn.setStyleSheet("background-color: #e74c3c; color: white; font-weight: bold; padding: 10px; border-radius: 4px;")
        self.delete_btn.clicked.connect(self.delete_product)
        action_layout.addWidget(self.delete_btn)
        
        right_layout.addLayout(action_layout)
        
        layout.addWidget(right_panel, stretch=2)
        
        # Bloqueo de seguridad para Cajeros
        if self.current_user.role != "Administrador":
            left_panel.setEnabled(False)
            self.save_btn.setText("🔒 Solo Lectura (Admin)")
            self.delete_btn.setVisible(False)
            self.setWindowTitle("Inventario: Consulta de Productos (MODO LECTURA)")

    def load_products(self):
        self.table.blockSignals(True)
        self.table.setRowCount(0)
        products = self.session.exec(select(Product)).all()
        for row, p in enumerate(products):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(p.barcode))
            self.table.setItem(row, 1, QTableWidgetItem(p.name))
            self.table.setItem(row, 2, QTableWidgetItem(p.category or ""))
            self.table.setItem(row, 3, QTableWidgetItem(f"{p.price:.2f}"))
            self.table.setItem(row, 4, QTableWidgetItem(str(p.stock)))
        self.table.blockSignals(False)

    def populate_form(self):
        selected = self.table.selectedItems()
        if not selected:
            return
            
        row = selected[0].row()
        barcode = self.table.item(row, 0).text()
        self.editing_barcode = barcode
        
        self.barcode_input.setText(barcode)
        # Congelamos el código de barras por llave primaria (Evitar líos con el ORM local)
        self.barcode_input.setReadOnly(True)
        self.barcode_input.setStyleSheet("padding: 5px; background-color: #ecf0f1;")
        
        self.name_input.setText(self.table.item(row, 1).text())
        self.category_input.setText(self.table.item(row, 2).text())
        
        price_str = self.table.item(row, 3).text()
        self.price_input.setValue(float(price_str))
        
        stock_str = self.table.item(row, 4).text()
        self.stock_input.setValue(int(stock_str))

    def clear_form(self):
        self.editing_barcode = None
        self.barcode_input.clear()
        self.barcode_input.setReadOnly(False)
        self.barcode_input.setStyleSheet("padding: 5px; background-color: white;")
        self.name_input.clear()
        self.category_input.clear()
        self.price_input.setValue(0.0)
        self.stock_input.setValue(0)
        self.table.clearSelection()

    def save_product(self):
        barcode = self.barcode_input.text().strip()
        name = self.name_input.text().strip()
        cat = self.category_input.text().strip()
        price = self.price_input.value()
        stock = self.stock_input.value()
        
        if not barcode or not name:
            QMessageBox.warning(self, "Campos Vacíos", "El código y el nombre son indispensables.")
            return
            
        try:
            target_barcode = self.editing_barcode if self.editing_barcode else barcode
            existing = self.session.exec(select(Product).where(Product.barcode == target_barcode)).first()
            
            if existing:
                existing.name = name
                existing.category = cat
                existing.price = price
                existing.stock = stock
                existing.barcode = barcode # Por si fue destrabado intencionalmente
                self.session.add(existing)
                msg = "Información del Producto guardada exitosamente."
            else:
                new_p = Product(barcode=barcode, name=name, category=cat, price=price, stock=stock)
                self.session.add(new_p)
                msg = "Nuevo Producto añadido al inventario."
                
            self.session.commit()
            self.load_products()
            self.clear_form()
            QMessageBox.information(self, "Almacenado", msg)
        except Exception as e:
            QMessageBox.critical(self, "Error al Guardar", f"Conflicto de integridad (el código ya existe):\n{str(e)}")
            self.session.rollback()

    def delete_product(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Selección", "Haga clic en una fila del inventario.")
            return
            
        row = selected[0].row()
        barcode = self.table.item(row, 0).text()
        name = self.table.item(row, 1).text()
        
        reply = QMessageBox.question(self, "Confirmación Crítica", f"¿Eliminar definitivamente '{name}' del sistema?", QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            prod = self.session.exec(select(Product).where(Product.barcode == barcode)).first()
            if prod:
                self.session.delete(prod)
                self.session.commit()
                self.load_products()
                self.clear_form()

    def closeEvent(self, event):
        self.session.close()
        event.accept()
