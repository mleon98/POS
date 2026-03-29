from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout, QMessageBox
from PySide6.QtCore import Qt
from sqlmodel import Session
from models.engine import engine
from services.user_service import UserService

class LoginWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("POS - Inicio de Sesión")
        self.resize(400, 300)
        
        self.session = Session(engine)
        self.service = UserService(self.session)
        self.logged_in_user = None
        
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(15)
        
        title = QLabel("🔒 Acceso al Sistema POS")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        layout.addStretch()
        
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Usuario (ej. admin o cajero)")
        self.user_input.setStyleSheet("padding: 10px; font-size: 16px;")
        layout.addWidget(self.user_input)
        
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Contraseña (ej. 123)")
        self.pass_input.setEchoMode(QLineEdit.Password)
        self.pass_input.setStyleSheet("padding: 10px; font-size: 16px;")
        self.pass_input.returnPressed.connect(self.attempt_login)
        layout.addWidget(self.pass_input)
        
        layout.addStretch()
        
        self.login_btn = QPushButton("ENTRAR")
        self.login_btn.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold; font-size: 18px; padding: 15px;")
        self.login_btn.clicked.connect(self.attempt_login)
        layout.addWidget(self.login_btn)

    def attempt_login(self):
        username = self.user_input.text().strip()
        password = self.pass_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "Error", "Ingrese usuario y contraseña.")
            return
            
        user = self.service.authenticate(username, password)
        if user:
            self.logged_in_user = user
            self.accept()
        else:
            QMessageBox.critical(self, "Acceso Denegado", "Credenciales incorrectas.")
            self.pass_input.clear()
            
    def closeEvent(self, event):
        self.session.close()
        event.accept()
