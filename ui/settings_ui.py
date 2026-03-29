from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFormLayout, QDoubleSpinBox, QMessageBox, QGroupBox
)
from sqlmodel import Session
from models.engine import engine
from services.settings_service import SettingsService

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configuración de la Empresa")
        self.resize(450, 450)
        
        self.session = Session(engine)
        self.service = SettingsService(self.session)
        self.config = self.service.get_config()
        
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.setStyleSheet("QDialog { background-color: #F4F6F9; } QGroupBox { font-size: 16px; font-weight: bold; } QLineEdit, QDoubleSpinBox { padding: 10px; font-size: 16px; border: 1px solid #BDC3C7; border-radius: 4px; }")
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(25, 25, 25, 25)
        
        group = QGroupBox("Datos Fiscales del Negocio")
        form = QFormLayout(group)
        form.setSpacing(15)
        
        self.name_input = QLineEdit()
        self.rut_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.address_input = QLineEdit()
        self.email_input = QLineEdit()
        
        self.iva_input = QDoubleSpinBox()
        self.iva_input.setSuffix(" %")
        self.iva_input.setDecimals(1)
        self.iva_input.setRange(0, 100)
        
        form.addRow("Razón Social:", self.name_input)
        form.addRow("RUT Fiscal:", self.rut_input)
        form.addRow("Teléfono:", self.phone_input)
        form.addRow("Dirección:", self.address_input)
        form.addRow("Email:", self.email_input)
        form.addRow("Tasa de IVA:", self.iva_input)
        
        layout.addWidget(group)
        layout.addStretch()
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        save_btn = QPushButton("💾 Guardar Cambios")
        save_btn.setStyleSheet("background-color: #27AE60; color: white; padding: 15px; font-weight: bold; font-size: 16px; border-radius: 6px; border: none;")
        save_btn.clicked.connect(self.save)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)

    def load_data(self):
        self.name_input.setText(self.config.name)
        self.rut_input.setText(self.config.rut)
        self.phone_input.setText(self.config.phone)
        self.address_input.setText(self.config.address)
        self.email_input.setText(self.config.email)
        self.iva_input.setValue(self.config.iva_rate)

    def save(self):
        try:
            self.service.update_config(
                name=self.name_input.text().strip(),
                rut=self.rut_input.text().strip(),
                phone=self.phone_input.text().strip(),
                address=self.address_input.text().strip(),
                email=self.email_input.text().strip(),
                iva_rate=self.iva_input.value()
            )
            QMessageBox.information(self, "Actualizado", "Configuración y Tasas guardadas correctamente.\nSe aplicarán a las próximas boletas/facturas.")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error al guardar", str(e))

    def closeEvent(self, event):
        self.session.close()
        event.accept()
