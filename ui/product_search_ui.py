from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox
)
from PySide6.QtCore import Qt
from sqlmodel import Session, select
from models.engine import engine
from models.schema import Product

class ProductSearchDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔍 Buscar y Seleccionar Producto")
        self.resize(800, 500)
        
        self.session = Session(engine)
        self.selected_product = None
        
        self.setup_ui()
        self.load_products()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # --- Barra de Búsqueda ---
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Escriba el nombre o código del producto...")
        self.search_input.setStyleSheet("padding: 10px; font-size: 14px; border-radius: 5px; border: 1px solid #ccc;")
        self.search_input.textChanged.connect(self.filter_products)
        search_layout.addWidget(self.search_input)
        
        layout.addLayout(search_layout)
        
        # --- Tabla de Resultados ---
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Código", "Nombre", "Precio", "Stock"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self.select_product)
        layout.addWidget(self.table)
        
        # --- Footer ---
        footer_layout = QHBoxLayout()
        self.select_btn = QPushButton("✅ Seleccionar Producto (o Doble Clic)")
        self.select_btn.setStyleSheet("background-color: #27ae60; color: white; padding: 12px; font-weight: bold; border-radius: 4px;")
        self.select_btn.clicked.connect(self.select_product)
        footer_layout.addWidget(self.select_btn)
        
        self.cancel_btn = QPushButton("Cerrar")
        self.cancel_btn.setStyleSheet("padding: 12px; border-radius: 4px;")
        self.cancel_btn.clicked.connect(self.reject)
        footer_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(footer_layout)

    def load_products(self):
        self.table.setRowCount(0)
        products = self.session.exec(select(Product)).all()
        for row, p in enumerate(products):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(p.barcode))
            self.table.setItem(row, 1, QTableWidgetItem(p.name))
            self.table.setItem(row, 2, QTableWidgetItem(f"${p.price:.2f}"))
            self.table.setItem(row, 3, QTableWidgetItem(str(p.stock)))

    def filter_products(self):
        text = self.search_input.text().lower()
        for row in range(self.table.rowCount()):
            barcode = self.table.item(row, 0).text().lower()
            name = self.table.item(row, 1).text().lower()
            if text in barcode or text in name:
                self.table.setRowHidden(row, False)
            else:
                self.table.setRowHidden(row, True)

    def select_product(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Selección", "Haga clic en un producto de la lista.")
            return
            
        row = selected[0].row()
        barcode = self.table.item(row, 0).text()
        self.selected_product = self.session.exec(select(Product).where(Product.barcode == barcode)).first()
        self.accept()

    def closeEvent(self, event):
        self.session.close()
        event.accept()
