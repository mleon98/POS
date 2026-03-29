from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QGroupBox, QFormLayout
)
from PySide6.QtCore import Qt
from sqlmodel import Session
from models.engine import engine
from models.schema import Supplier
from services.supplier_service import SupplierService

class SupplierDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Gestión de Proveedores")
        self.resize(950, 550)
        
        self.session = Session(engine)
        self.service = SupplierService(self.session)
        
        self.selected_supplier_id = None
        self.selected_supplier_name = None
        self.editing_id = None 

        self.setup_ui()
        self.load_suppliers()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(20)
        
        # --- Panel Izquierdo (Formulario) ---
        left_panel = QGroupBox("Datos del Proveedor")
        left_panel.setStyleSheet("QGroupBox { font-size: 16px; font-weight: bold; border: 1px solid #ccc; border-radius: 5px; margin-top: 10px; } QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }")
        
        left_layout = QVBoxLayout(left_panel)
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignRight)
        form_layout.setSpacing(10)
        
        self.doc_input = QLineEdit()
        self.doc_input.setPlaceholderText("Ej. 76.000.000-0")
        self.doc_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("RUT / Documento:", self.doc_input)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Razón Social")
        self.name_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Razón Social:", self.name_input)

        self.contact_input = QLineEdit()
        self.contact_input.setPlaceholderText("Ej. Juan Pérez")
        self.contact_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Contacto Comercial:", self.contact_input)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("ventas@proveedor.cl")
        self.email_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Email:", self.email_input)
        
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+56 9 1234 5678")
        self.phone_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Teléfono:", self.phone_input)

        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText("Dirección")
        self.address_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Dirección:", self.address_input)
        
        left_layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Guardar / Actualizar")
        self.save_btn.setStyleSheet("background-color: #2980b9; color: white; padding: 10px; font-weight: bold; border-radius: 4px;")
        self.save_btn.clicked.connect(self.save_supplier)
        btn_layout.addWidget(self.save_btn)
        
        self.clear_btn = QPushButton("Limpiar Formulario")
        self.clear_btn.setStyleSheet("padding: 10px; border-radius: 4px;")
        self.clear_btn.clicked.connect(self.clear_form)
        btn_layout.addWidget(self.clear_btn)
        
        left_layout.addLayout(btn_layout)
        left_layout.addStretch()
        
        layout.addWidget(left_panel, stretch=1)
        
        # --- Panel Derecho (Tabla) ---
        right_panel = QGroupBox("Directorio de Proveedores")
        right_panel.setStyleSheet("QGroupBox { font-size: 16px; font-weight: bold; border: 1px solid #ccc; border-radius: 5px; margin-top: 10px; } QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }")
        
        right_layout = QVBoxLayout(right_panel)
        
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "RUT", "Razón Social", "Contacto", "Teléfono"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.itemSelectionChanged.connect(self.populate_form)
        
        right_layout.addWidget(self.table)
        
        action_layout = QHBoxLayout()
        self.select_btn = QPushButton("✔ SELECCIONAR PROVEEDOR PARA COMPRA")
        self.select_btn.setStyleSheet("background-color: #8e44ad; color: white; font-size: 16px; font-weight: bold; padding: 15px; border-radius: 5px;")
        self.select_btn.clicked.connect(self.select_supplier)
        action_layout.addWidget(self.select_btn)
        
        right_layout.addLayout(action_layout)
        
        layout.addWidget(right_panel, stretch=2)

    def load_suppliers(self):
        self.table.blockSignals(True)
        self.table.setRowCount(0)
        suppliers = self.service.get_suppliers()
        for row, s in enumerate(suppliers):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(s.id)))
            self.table.setItem(row, 1, QTableWidgetItem(s.document_id))
            self.table.setItem(row, 2, QTableWidgetItem(s.name))
            self.table.setItem(row, 3, QTableWidgetItem(s.contact_person or ""))
            self.table.setItem(row, 4, QTableWidgetItem(s.phone or ""))
        self.table.blockSignals(False)

    def populate_form(self):
        selected = self.table.selectedItems()
        if not selected:
            return
            
        row = selected[0].row()
        s_id = int(self.table.item(row, 0).text())
        self.editing_id = s_id
        
        supplier = self.session.get(Supplier, s_id)
        if supplier:
            self.doc_input.setText(supplier.document_id)
            self.doc_input.setReadOnly(True)
            self.doc_input.setStyleSheet("padding: 5px; background-color: #ecf0f1;") 

            self.name_input.setText(supplier.name)
            self.contact_input.setText(supplier.contact_person or "")
            self.email_input.setText(supplier.email or "")
            self.phone_input.setText(supplier.phone or "")
            self.address_input.setText(supplier.address or "")

    def save_supplier(self):
        doc = self.doc_input.text().strip()
        name = self.name_input.text().strip()
        contact = self.contact_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()
        address = self.address_input.text().strip()
        
        if not doc or not name:
            QMessageBox.warning(self, "Campos Vacíos", "El RUT y el nombre son obligatorios.")
            return
            
        try:
            if self.editing_id:
                self.service.update_supplier(self.editing_id, name=name, contact_person=contact, email=email, phone=phone, address=address)
                msg = "Datos del proveedor modificados exitosamente."
            else:
                self.service.create_supplier(doc, name, email, phone, contact, address)
                msg = "Nuevo proveedor registrado."
                
            self.clear_form()
            self.load_suppliers()
            QMessageBox.information(self, "Éxito", msg)
        except Exception as e:
            QMessageBox.critical(self, "Error al Guardar", f"Error: {str(e)}")

    def clear_form(self):
        self.editing_id = None
        self.doc_input.clear()
        self.doc_input.setReadOnly(False)
        self.doc_input.setStyleSheet("padding: 5px; background-color: white;")
        self.name_input.clear()
        self.contact_input.clear()
        self.email_input.clear()
        self.phone_input.clear()
        self.address_input.clear()
        self.table.clearSelection()

    def select_supplier(self):
        selected_items = self.table.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Selección", "Primero haz clic en la fila de un proveedor.")
            return
            
        row = selected_items[0].row()
        self.selected_supplier_id = int(self.table.item(row, 0).text())
        self.selected_supplier_name = self.table.item(row, 2).text()
        self.accept()

    def closeEvent(self, event):
        self.session.close()
        event.accept()
