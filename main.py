import sys
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
from PySide6.QtGui import QIcon
from PySide6.QtCore import QSharedMemory
from ui.login_ui import LoginWindow
from ui.main_window import MainWindow
from models.engine import create_db_and_tables
from dotenv import load_dotenv

import os

def resource_path(relative_path):
    """ Obtener ruta absoluta para recursos, funciona para dev y para PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def main():
    # Cargar variables de entorno desde el archivo .env
    load_dotenv()
    
    app = QApplication(sys.argv)
    
    # --- PREVENIR MULTIPLES INSTANCIAS ---
    shared_memory = QSharedMemory("POS_SINGLE_INSTANCE_MEMORY_LOCK")
    if not shared_memory.create(1):
        QMessageBox.critical(
            None, 
            "Sistema ya en uso", 
            "El Punto de Venta ya se encuentra en ejecución en este equipo.\n\nPor favor, maxímízalo desde la barra de tareas o ciérralo completamente antes de abrir otra instancia para evitar daños en la Base de Datos."
        )
        sys.exit(1)

    # Inicializa las tablas y base de datos si no existen
    create_db_and_tables()

    app.setStyle("Fusion")
    
    # --- Icono Global Profesional ---
    # Aplica al Login, Ventana Principal y todos los Dialogs
    app_icon = QIcon(resource_path("icon.png"))
    app.setWindowIcon(app_icon)
    
    # 1. Mostrar pantalla de Login
    login = LoginWindow()
    if login.exec() == QDialog.Accepted:
        # Recuperamos el modelo de usuario que ha iniciado sesion
        user = login.logged_in_user
        
        # 2. Iniciar la ventana principal pasándole la identidad
        window = MainWindow(current_user=user)
        window.showMaximized()
        
        sys.exit(app.exec())
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()
