from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QGroupBox, QFormLayout
)
from PySide6.QtCore import Qt
from sqlmodel import Session
from models.engine import engine
from models.schema import Customer
from services.customer_service import CustomerService

class CustomerDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Gestión de Clientes")
        self.resize(950, 550)
        
        self.session = Session(engine)
        self.service = CustomerService(self.session)
        
        self.selected_customer_id = None
        self.selected_customer_name = None
        self.editing_id = None 

        self.setup_ui()
        self.load_customers()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(20)
        
        # --- Panel Izquierdo (Formulario) ---
        left_panel = QGroupBox("Datos del Cliente")
        left_panel.setStyleSheet("QGroupBox { font-size: 16px; font-weight: bold; border: 1px solid #ccc; border-radius: 5px; margin-top: 10px; } QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }")
        
        left_layout = QVBoxLayout(left_panel)
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignRight)
        form_layout.setSpacing(10)
        
        self.doc_input = QLineEdit()
        self.doc_input.setPlaceholderText("Ej. 12345678")
        self.doc_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Documento (RUT/DNI):", self.doc_input)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej. Juan Pérez")
        self.name_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Nombre Completo:", self.name_input)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("opcional@correo.com")
        self.email_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Email:", self.email_input)
        
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+123456789")
        self.phone_input.setStyleSheet("padding: 5px;")
        form_layout.addRow("Teléfono:", self.phone_input)
        
        left_layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Guardar / Actualizar")
        self.save_btn.setStyleSheet("background-color: #2980b9; color: white; padding: 10px; font-weight: bold; border-radius: 4px;")
        self.save_btn.clicked.connect(self.save_customer)
        btn_layout.addWidget(self.save_btn)
        
        self.clear_btn = QPushButton("Limpiar Formulario")
        self.clear_btn.setStyleSheet("padding: 10px; border-radius: 4px;")
        self.clear_btn.clicked.connect(self.clear_form)
        btn_layout.addWidget(self.clear_btn)
        
        left_layout.addLayout(btn_layout)
        left_layout.addStretch()
        
        layout.addWidget(left_panel, stretch=1)
        
        # --- Panel Derecho (Tabla) ---
        right_panel = QGroupBox("Directorio de Clientes")
        right_panel.setStyleSheet("QGroupBox { font-size: 16px; font-weight: bold; border: 1px solid #ccc; border-radius: 5px; margin-top: 10px; } QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }")
        
        right_layout = QVBoxLayout(right_panel)
        
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Documento", "Nombre", "Email", "Teléfono"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        # CONECTAR SELECCIÓN A AUTORRELLENADO
        self.table.itemSelectionChanged.connect(self.populate_form)
        
        right_layout.addWidget(self.table)
        
        action_layout = QHBoxLayout()
        self.select_btn = QPushButton("✔ SELECCIONAR CLIENTE PARA LA VENTA")
        self.select_btn.setStyleSheet("background-color: #27ae60; color: white; font-size: 16px; font-weight: bold; padding: 15px; border-radius: 5px;")
        self.select_btn.clicked.connect(self.select_customer)
        action_layout.addWidget(self.select_btn)
        
        right_layout.addLayout(action_layout)
        
        layout.addWidget(right_panel, stretch=2)

    def load_customers(self):
        self.table.blockSignals(True) # Prevenir trigger circular
        self.table.setRowCount(0)
        customers = self.service.get_all()
        for row, c in enumerate(customers):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(c.id)))
            self.table.setItem(row, 1, QTableWidgetItem(c.document_id))
            self.table.setItem(row, 2, QTableWidgetItem(c.name))
            self.table.setItem(row, 3, QTableWidgetItem(c.email or ""))
            self.table.setItem(row, 4, QTableWidgetItem(c.phone or ""))
        self.table.blockSignals(False)

    def populate_form(self):
        selected = self.table.selectedItems()
        if not selected:
            return
            
        row = selected[0].row()
        self.editing_id = int(self.table.item(row, 0).text())
        self.doc_input.setText(self.table.item(row, 1).text())
        
        # Desactivamos el cambio de documento por seguridad si editamos
        self.doc_input.setReadOnly(True)
        self.doc_input.setStyleSheet("padding: 5px; background-color: #ecf0f1;") 

        self.name_input.setText(self.table.item(row, 2).text())
        self.email_input.setText(self.table.item(row, 3).text())
        self.phone_input.setText(self.table.item(row, 4).text())

    def save_customer(self):
        doc = self.doc_input.text().strip()
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()
        
        if not doc or not name:
            QMessageBox.warning(self, "Campos Vacíos", "El documento y el nombre son obligatorios.")
            return
            
        try:
            if self.editing_id:
                # Actualiza uno existente
                self.service.update_customer(self.editing_id, name=name, email=email, phone=phone)
                msg = "Datos del cliente modificados exitosamente."
            else:
                # Crea uno nuevo
                self.service.add_customer(doc, name, email, phone)
                msg = "Nuevo cliente registrado."
                
            self.clear_form()
            self.load_customers()
            QMessageBox.information(self, "Éxito", msg)
        except Exception as e:
            QMessageBox.critical(self, "Error al Guardar", f"Error (Tal vez el Documento ya exista): {str(e)}")

    def clear_form(self):
        self.editing_id = None
        self.doc_input.clear()
        self.doc_input.setReadOnly(False)
        self.doc_input.setStyleSheet("padding: 5px; background-color: white;")
        self.name_input.clear()
        self.email_input.clear()
        self.phone_input.clear()
        self.table.clearSelection()

    def select_customer(self):
        selected_items = self.table.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Selección", "Primero haz clic en la fila de un cliente.")
            return
            
        row = selected_items[0].row()
        self.selected_customer_id = int(self.table.item(row, 0).text())
        self.selected_customer_name = self.table.item(row, 2).text()
        self.accept()

    def closeEvent(self, event):
        self.session.close()
        event.accept()
