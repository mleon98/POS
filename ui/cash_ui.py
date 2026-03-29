import os
from datetime import datetime
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QMessageBox, QFrame, QGridLayout
)
from PySide6.QtCore import Qt
from sqlmodel import Session, select
from models.engine import engine
from models.schema import Sale

class CashOptionsDialog(QDialog):
    def __init__(self, current_user, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Control de Arqueo y Cierre")
        self.resize(500, 480)
        self.current_user = current_user
        
        self.session = Session(engine)
        self.setup_ui()
        self.calculate_totals()

    def setup_ui(self):
        # Fondo limpio
        self.setStyleSheet("QDialog { background-color: #F0F2F5; }")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        title = QLabel("Cuadre de Caja - " + datetime.now().strftime("%d/%m/%Y"))
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2C3E50;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Tarjeta de desglose financiero
        self.frame = QFrame()
        self.frame.setStyleSheet("QFrame { background-color: #FFFFFF; border-radius: 8px; border: 1px solid #DCE1E6; padding: 25px; }")
        grid = QGridLayout(self.frame)
        grid.setSpacing(20)
        
        lbl_style = "font-size: 16px; font-weight: bold; color: #7F8C8D; border: none;"
        val_style = "font-size: 18px; font-weight: bold; color: #2C3E50; border: none; text-align: right;"
        
        self.lbl_efectivo = QLabel("$ 0.00")
        self.lbl_efectivo.setStyleSheet(val_style)
        self.lbl_tarjeta = QLabel("$ 0.00")
        self.lbl_tarjeta.setStyleSheet(val_style)
        self.lbl_transfer = QLabel("$ 0.00")
        self.lbl_transfer.setStyleSheet(val_style)
        
        self.lbl_total = QLabel("$ 0.00")
        self.lbl_total.setStyleSheet("font-size: 26px; font-weight: bold; color: #27AE60; border: none;")
        
        l1 = QLabel("💵 Ventas Efectivo:")
        l1.setStyleSheet(lbl_style)
        grid.addWidget(l1, 0, 0)
        grid.addWidget(self.lbl_efectivo, 0, 1)

        l2 = QLabel("💳 Ventas Tarjeta:")
        l2.setStyleSheet(lbl_style)
        grid.addWidget(l2, 1, 0)
        grid.addWidget(self.lbl_tarjeta, 1, 1)

        l3 = QLabel("🏦 Transferencias:")
        l3.setStyleSheet(lbl_style)
        grid.addWidget(l3, 2, 0)
        grid.addWidget(self.lbl_transfer, 2, 1)
        
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("border: 1px solid #ECF0F1;")
        grid.addWidget(line, 3, 0, 1, 2)
        
        l4 = QLabel("TOTAL ESPERADO:")
        l4.setStyleSheet("font-size: 20px; font-weight: bold; color: #34495E; border: none;")
        grid.addWidget(l4, 4, 0)
        grid.addWidget(self.lbl_total, 4, 1)

        layout.addWidget(self.frame)
        layout.addStretch()
        
        # Botones de Acción
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        self.btn_print = QPushButton("🖨 Arqueo Parcial (X)")
        self.btn_print.setStyleSheet("QPushButton { background-color: #F39C12; color: white; padding: 15px; font-size: 16px; font-weight: bold; border-radius: 6px; border: none; } QPushButton:hover { background-color: #F1C40F; }")
        self.btn_print.clicked.connect(self.print_x_report)
        btn_layout.addWidget(self.btn_print)
        
        self.btn_close = QPushButton("🔒 Cierre de Caja (Z)")
        self.btn_close.setStyleSheet("QPushButton { background-color: #E74C3C; color: white; padding: 15px; font-size: 16px; font-weight: bold; border-radius: 6px; border: none; } QPushButton:hover { background-color: #C0392B; }")
        self.btn_close.clicked.connect(self.print_z_report)
        btn_layout.addWidget(self.btn_close)
        
        layout.addLayout(btn_layout)

    def calculate_totals(self):
        sales = self.session.exec(select(Sale)).all()
        today = datetime.now().date()
        
        self.efectivo = 0.0
        self.tarjeta = 0.0
        self.transfer = 0.0
        
        for sale in sales:
            if sale.timestamp.date() == today:
                if sale.payment_method == "Efectivo":
                    self.efectivo += sale.total_amount
                elif sale.payment_method == "Tarjeta":
                    self.tarjeta += sale.total_amount
                elif sale.payment_method == "Transferencia":
                    self.transfer += sale.total_amount
                    
        self.total_day = self.efectivo + self.tarjeta + self.transfer
        
        self.lbl_efectivo.setText(f"$ {self.efectivo:.2f}")
        self.lbl_tarjeta.setText(f"$ {self.tarjeta:.2f}")
        self.lbl_transfer.setText(f"$ {self.transfer:.2f}")
        self.lbl_total.setText(f"$ {self.total_day:.2f}")

    def generate_report_text(self, report_type):
        lines = [
            "======================================",
            f"      === REPORT DE CAJA ({report_type}) ===",
            "======================================",
            f"Fecha y Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            f"Operador en Turno: {self.current_user.name} ({self.current_user.role})",
            "--------------------------------------",
            f"Ingresos en Efectivo:    ${self.efectivo:.2f}",
            f"Ingresos por Tarjeta:    ${self.tarjeta:.2f}",
            f"Ingresos Transferencia:  ${self.transfer:.2f}",
            "--------------------------------------",
            f"GRAN TOTAL RECAUDADO:    ${self.total_day:.2f}",
            "======================================"
        ]
        return "\n".join(lines)

    def print_x_report(self):
        content = self.generate_report_text("ARQUEO PARCIAL X")
        filename = f"Arqueo_X_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        QMessageBox.information(self, "Ticket Parcial Generado", f"El ticket de arqueo estadístico se generó en:\n{os.path.abspath(filename)}")

    def print_z_report(self):
        reply = QMessageBox.question(
            self, "Confirmar Cierre Zeta", 
            "El Cierre Z es el registro contable final del día.\n¿Desea cerrar la caja ahora?", 
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            content = self.generate_report_text("CIERRE DEFINITIVO Z")
            filename = f"Cierre_Z_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(filename, "w", encoding="utf-8") as f:
                f.write(content)
            QMessageBox.information(self, "Sistema de Cajas", f"Operación Completada.\nArchivo de cierre emitido:\n{os.path.abspath(filename)}")
            self.accept()

    def closeEvent(self, event):
        self.session.close()
        event.accept()
