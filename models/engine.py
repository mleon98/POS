from sqlmodel import create_engine, SQLModel
import os
import sys
import sqlite3

# Create SQLite database in the root of the project or next to the EXE
if getattr(sys, 'frozen', False):
    # Si es el archivo .exe (PyInstaller)
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Si es el código fuente original
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sqlite_file_name = os.path.join(BASE_DIR, "database.db")
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, echo=False)

def create_db_and_tables():
    from models.schema import Product, Sale, SaleItem, User, Customer, CompanyConfig, Supplier, Purchase, PurchaseItem
    SQLModel.metadata.create_all(engine)
    
    # Parches de esquema manuales para base de datos SQLite persistente
    try:
        with sqlite3.connect(sqlite_file_name) as conn:
            conn.execute("ALTER TABLE sale ADD COLUMN document_type VARCHAR DEFAULT 'Boleta Exenta'")
    except sqlite3.OperationalError:
        pass
        
    try:
        with sqlite3.connect(sqlite_file_name) as conn:
            conn.execute("ALTER TABLE companyconfig ADD COLUMN default_margin FLOAT DEFAULT 30.0")
    except sqlite3.OperationalError:
        pass

    try:
        with sqlite3.connect(sqlite_file_name) as conn:
            conn.execute("ALTER TABLE product ADD COLUMN cost FLOAT DEFAULT 0.0")
    except sqlite3.OperationalError:
        pass

    # --- Seeder: Datos Iniciales si la BD está vacía ---
    from sqlmodel import Session, select
    with Session(engine) as session:
        # 1. Usuario Admin
        user = session.exec(select(User)).first()
        if not user:
            default_admin = User(
                username="admin",
                password="123", # En producción usar hash
                role="Administrador",
                name="Administrador Principal"
            )
            session.add(default_admin)
            
        # 2. Configuración Empresa
        config = session.exec(select(CompanyConfig)).first()
        if not config:
            default_config = CompanyConfig()
            session.add(default_config)
            
        # 3. Cliente Eventual (RUT 99.999.999-9)
        customer = session.exec(select(Customer)).first()
        if not customer:
            gen_customer = Customer(
                document_id="99.999.999-9",
                name="Cliente Eventual",
                email="cliente@eventual.cl",
                phone="+56 9 9999 9999"
            )
            session.add(gen_customer)

        # 4. Productos de Supermercado (si no hay ninguno)
        prod_count = session.exec(select(Product)).first()
        if not prod_count:
            market_products = [
                Product(barcode="7801001001001", name="Arroz Largo Grano 1kg", cost=850.0, price=1290.0, stock=10, category="Abarrotes"),
                Product(barcode="7801001001002", name="Aceite Maravilla 1L", cost=1500.0, price=2490.0, stock=10, category="Aceites"),
                Product(barcode="7801001001003", name="Leche Entera 1L", cost=700.0, price=1050.0, stock=10, category="Lácteos"),
                Product(barcode="7801001001004", name="Fideos Espagueti 400g", cost=600.0, price=950.0, stock=10, category="Abarrotes"),
                Product(barcode="7801001001005", name="Detergente Liquido 3L", cost=5500.0, price=8990.0, stock=10, category="Limpieza"),
                Product(barcode="7801001001006", name="Pack Papel Higiénico 12u", cost=4200.0, price=6550.0, stock=10, category="Higiene"),
                Product(barcode="7801001001007", name="Bebida Cola 2.5L", cost=1200.0, price=1990.0, stock=10, category="Bebidas"),
                Product(barcode="7801001001008", name="Café Instantáneo 170g", cost=3500.0, price=5490.0, stock=10, category="Despensa"),
                Product(barcode="7801001001009", name="Azúcar Granulada 1kg", cost=900.0, price=1350.0, stock=10, category="Despensa"),
                Product(barcode="7801001001010", name="Galletas Surtidas 400g", cost=800.0, price=1190.0, stock=10, category="Snacks")
            ]
            for p in market_products:
                session.add(p)
            
        session.commit()
