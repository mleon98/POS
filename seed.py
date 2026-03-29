from sqlmodel import Session, select
from models.engine import engine, create_db_and_tables
from models.schema import Product, Customer, User

def populate_mock_data():
    create_db_and_tables()
    
    mock_products = [
        Product(barcode="1001", name="Refresco Cola 2L", price=2.50, stock=50, category="Bebidas"),
        Product(barcode="1002", name="Agua Mineral 1L", price=1.00, stock=100, category="Bebidas"),
        Product(barcode="1003", name="Harina Pan 1Kg", price=1.20, stock=200, category="Alimentos"),
        Product(barcode="1004", name="Arroz Blanco 1Kg", price=1.10, stock=150, category="Alimentos"),
        Product(barcode="1005", name="Pasta Espagueti 500g", price=0.90, stock=120, category="Alimentos"),
        Product(barcode="1006", name="Salsa de Tomate 300g", price=1.50, stock=80, category="Salsas"),
        Product(barcode="1007", name="Atún en Lata 140g", price=2.00, stock=60, category="Enlatados"),
        Product(barcode="1008", name="Café Molido 250g", price=3.50, stock=40, category="Bebidas"),
        Product(barcode="1009", name="Azúcar Refinada 1Kg", price=1.30, stock=100, category="Alimentos"),
        Product(barcode="1010", name="Galletas de Chocolate", price=0.80, stock=70, category="Snacks"),
    ]

    mock_customer = Customer(document_id="00000000", name="Consumidor Final", email="noreply@ejemplo.com")

    # Crear Usuarios: un Admin y un Cajero
    admin_user = User(username="admin", password="123", role="Administrador", name="Super Admin")
    cashier_user = User(username="cajero", password="123", role="Cajero", name="Juan Cajero")

    with Session(engine) as session:
        existing_product = session.exec(select(Product)).first()
        if existing_product is None:
            session.add_all(mock_products)
            session.add(mock_customer)
            session.add(admin_user)
            session.add(cashier_user)
            session.commit()
            print("¡Éxito! Base de datos inicializada con: productos, un cliente y 2 usuarios (admin y cajero).")
        else:
            print("Los datos de prueba ya estaban en la base de datos.")

if __name__ == "__main__":
    populate_mock_data()
