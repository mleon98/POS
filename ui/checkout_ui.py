from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFrame, QMessageBox
)
from PySide6.QtCore import Qt

class CheckoutDialog(QDialog):
    def __init__(self, total_amount, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Completa la Transacción")
        self.resize(500, 600)
        
        self.total_amount = total_amount
        self.selected_method = "Efectivo"
        
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        title = QLabel("Detalle de Cobro")
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: #2C3E50;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Monto a Pagar
        total_lbl = QLabel(f"TOTAL A COBRAR: ${self.total_amount:.2f}")
        total_lbl.setStyleSheet("font-size: 32px; font-weight: bold; color: #27AE60; background-color: #E8F8F5; border-radius: 8px; padding: 25px;")
        total_lbl.setAlignment(Qt.AlignCenter)
        layout.addWidget(total_lbl)
        
        # Métodos de Pago
        method_lbl = QLabel("Seleccione Método de Pago:")
        method_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #7F8C8D;")
        layout.addWidget(method_lbl)
        
        methods_layout = QHBoxLayout()
        self.btn_cash = QPushButton("💵 Efectivo")
        self.btn_card = QPushButton("💳 Tarjeta")
        self.btn_transfer = QPushButton("🏦 Transferencia")
        
        btn_style = "QPushButton { font-size: 16px; font-weight: bold; padding: 15px; border-radius: 6px; background-color: #ECF0F1; border: 2px solid transparent; color: #2C3E50; } QPushButton:checked { border: 2px solid #3498DB; background-color: #D6EAF8; color: #2980B9; }"
        
        for btn in (self.btn_cash, self.btn_card, self.btn_transfer):
            btn.setStyleSheet(btn_style)
            btn.setCheckable(True)
            methods_layout.addWidget(btn)
            
        self.btn_cash.setChecked(True)
        
        self.btn_cash.clicked.connect(lambda: self.set_method("Efectivo"))
        self.btn_card.clicked.connect(lambda: self.set_method("Tarjeta"))
        self.btn_transfer.clicked.connect(lambda: self.set_method("Transferencia"))
        
        layout.addLayout(methods_layout)
        
        # Efectivo Recibido y Cambio
        self.cash_container = QFrame()
        cash_layout = QVBoxLayout(self.cash_container)
        cash_layout.setContentsMargins(0, 10, 0, 10)
        
        received_lbl = QLabel("Monto Recibido del Cliente ($):")
        received_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #7F8C8D;")
        cash_layout.addWidget(received_lbl)
        
        self.received_input = QLineEdit()
        self.received_input.setStyleSheet("font-size: 30px; font-weight: bold; padding: 15px; border: 2px solid #BDC3C7; border-radius: 6px;")
        self.received_input.setPlaceholderText("0.00")
        self.received_input.textChanged.connect(self.calculate_change)
        cash_layout.addWidget(self.received_input)
        
        self.change_lbl = QLabel("Vuelto / Cambio: $ 0.00")
        self.change_lbl.setStyleSheet("font-size: 24px; font-weight: bold; color: #E74C3C; margin-top: 10px;")
        self.change_lbl.setAlignment(Qt.AlignCenter)
        cash_layout.addWidget(self.change_lbl)
        
        layout.addWidget(self.cash_container)
        layout.addStretch()
        
        # Procesar
        self.confirm_btn = QPushButton("PROCESAR PAGO 🚀")
        self.confirm_btn.setStyleSheet("QPushButton { background-color: #2980B9; color: white; font-size: 20px; font-weight: bold; padding: 20px; border-radius: 8px; } QPushButton:hover { background-color: #3498DB; }")
        self.confirm_btn.clicked.connect(self.process_payment)
        layout.addWidget(self.confirm_btn)

    def set_method(self, method):
        self.selected_method = method
        self.btn_cash.setChecked(method == "Efectivo")
        self.btn_card.setChecked(method == "Tarjeta")
        self.btn_transfer.setChecked(method == "Transferencia")
        
        self.cash_container.setVisible(method == "Efectivo")
        if method != "Efectivo":
            self.received_input.clear()
            self.change_lbl.setText("Vuelto / Cambio: $ 0.00")

    def calculate_change(self):
        try:
            received = float(self.received_input.text())
        except ValueError:
            received = 0.0
            
        change = received - self.total_amount
        if change >= 0:
            self.change_lbl.setStyleSheet("font-size: 24px; font-weight: bold; color: #27AE60; margin-top: 10px;")
        else:
            self.change_lbl.setStyleSheet("font-size: 24px; font-weight: bold; color: #E74C3C; margin-top: 10px;")
            
        self.change_lbl.setText(f"Vuelto / Cambio: $ {change:.2f}")

    def process_payment(self):
        if self.selected_method == "Efectivo":
            try:
                received = float(self.received_input.text())
                if received < self.total_amount and received > 0.001:
                    QMessageBox.warning(self, "Fondos Insuficientes", f"El monto recibido (${received:.2f}) es menor al total a pagar (${self.total_amount:.2f}).")
                    return
            except ValueError:
                 QMessageBox.warning(self, "Error", "Monto recibido inválido.")
                 return
                 
        self.accept()
