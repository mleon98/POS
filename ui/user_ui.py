from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QGroupBox, QFormLayout, QComboBox
)
from PySide6.QtCore import Qt
from sqlmodel import Session
from models.engine import engine
from services.user_service import UserService

class UserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Gestión de Usuarios Cajeros/Administrativos")
        self.resize(850, 500)
        
        self.session = Session(engine)
        self.service = UserService(self.session)
        self.editing_id = None 

        self.setup_ui()
        self.load_users()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(20)
        
        left_panel = QGroupBox("Datos del Usuario")
        left_panel.setStyleSheet("QGroupBox { font-size: 16px; font-weight: bold; }")
        left_layout = QVBoxLayout(left_panel)
        form_layout = QFormLayout()
        
        self.username_input = QLineEdit()
        form_layout.addRow("Usuario (Login):", self.username_input)
        
        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.Password)
        self.pass_input.setPlaceholderText("Solo si desea cambiarla")
        form_layout.addRow("Contraseña:", self.pass_input)
        
        self.name_input = QLineEdit()
        form_layout.addRow("Nombre Empleado:", self.name_input)
        
        self.role_input = QComboBox()
        self.role_input.addItems(["Cajero", "Administrador"])
        form_layout.addRow("Rol en el Sistema:", self.role_input)
        
        left_layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Guardar / Actualizar")
        self.save_btn.setStyleSheet("background-color: #2980b9; color: white; padding: 10px; font-weight: bold;")
        self.save_btn.clicked.connect(self.save_user)
        btn_layout.addWidget(self.save_btn)
        
        self.clear_btn = QPushButton("Nuevo")
        self.clear_btn.clicked.connect(self.clear_form)
        btn_layout.addWidget(self.clear_btn)
        
        left_layout.addLayout(btn_layout)
        left_layout.addStretch()
        
        layout.addWidget(left_panel, stretch=1)
        
        right_panel = QGroupBox("Lista de Usuarios")
        right_panel.setStyleSheet("QGroupBox { font-size: 16px; font-weight: bold; }")
        right_layout = QVBoxLayout(right_panel)
        
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["ID", "Usuario", "Nombre", "Rol"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.itemSelectionChanged.connect(self.populate_form)
        
        right_layout.addWidget(self.table)
        
        self.delete_btn = QPushButton("🗑 Eliminar Usuario")
        self.delete_btn.setStyleSheet("background-color: #e74c3c; color: white; font-weight: bold; padding: 10px;")
        self.delete_btn.clicked.connect(self.delete_user)
        right_layout.addWidget(self.delete_btn)
        
        layout.addWidget(right_panel, stretch=2)

    def load_users(self):
        self.table.blockSignals(True)
        self.table.setRowCount(0)
        users = self.service.get_all()
        for row, u in enumerate(users):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(u.id)))
            self.table.setItem(row, 1, QTableWidgetItem(u.username))
            self.table.setItem(row, 2, QTableWidgetItem(u.name))
            self.table.setItem(row, 3, QTableWidgetItem(u.role))
        self.table.blockSignals(False)

    def populate_form(self):
        selected = self.table.selectedItems()
        if not selected:
            return
            
        row = selected[0].row()
        self.editing_id = int(self.table.item(row, 0).text())
        self.username_input.setText(self.table.item(row, 1).text())
        self.username_input.setReadOnly(True) 
        self.name_input.setText(self.table.item(row, 2).text())
        self.role_input.setCurrentText(self.table.item(row, 3).text())
        self.pass_input.clear()

    def clear_form(self):
        self.editing_id = None
        self.username_input.clear()
        self.username_input.setReadOnly(False)
        self.pass_input.clear()
        self.name_input.clear()
        self.role_input.setCurrentIndex(0)
        self.table.clearSelection()

    def save_user(self):
        uname = self.username_input.text().strip()
        pwd = self.pass_input.text().strip()
        name = self.name_input.text().strip()
        role = self.role_input.currentText()
        
        if not uname or not name:
            QMessageBox.warning(self, "Error", "Usuario y Nombre son obligatorios.")
            return
            
        try:
            if self.editing_id:
                if pwd:
                    self.service.update_user(self.editing_id, name=name, role=role, password=pwd)
                else:
                    self.service.update_user(self.editing_id, name=name, role=role)
                msg = "Usuario actualizado."
            else:
                if not pwd:
                    QMessageBox.warning(self, "Error", "La contraseña es obligatoria para nuevos.")
                    return
                self.service.add_user(uname, pwd, name, role)
                msg = "Usuario creado."
                
            self.clear_form()
            self.load_users()
            QMessageBox.information(self, "Éxito", msg)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Ocurrió un error:\n{str(e)}")

    def delete_user(self):
        if not self.editing_id:
            QMessageBox.warning(self, "Error", "Seleccione un usuario.")
            return
            
        reply = QMessageBox.question(self, "Atención", f"¿Eliminar usuario?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.service.delete_user(self.editing_id)
            self.clear_form()
            self.load_users()

    def closeEvent(self, event):
        self.session.close()
        event.accept()
