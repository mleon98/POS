import pytest
from sqlmodel import SQLModel, Session, create_engine
from models.schema import Product, Sale, SaleItem
from services.inventory_service import InventoryService
from services.pos_service import PosService

# Base de datos en memoria volatil para pruebas rapidas
@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        # Añade un producto falso
        product = Product(barcode="1234", name="Agua", price=1.5, stock=10, category="Bebidas")
        session.add(product)
        session.commit()
        yield session

def test_get_product_by_barcode(session: Session):
    service = InventoryService(session)
    product = service.get_product_by_barcode("1234")
    assert product is not None
    assert product.name == "Agua"

def test_get_product_by_barcode_invalid(session: Session):
    service = InventoryService(session)
    product = service.get_product_by_barcode("9999")
    assert product is None

def test_update_stock(session: Session):
    service = InventoryService(session)
    product = service.get_product_by_barcode("1234")
    
    updated_product = service.update_stock(product.id, -2)
    assert updated_product.stock == 8

def test_update_stock_insufficient(session: Session):
    service = InventoryService(session)
    product = service.get_product_by_barcode("1234")
    
    with pytest.raises(ValueError, match="Stock insuficiente"):
        service.update_stock(product.id, -20)

def test_process_checkout(session: Session):
    inventory = InventoryService(session)
    pos = PosService(session)
    
    product = inventory.get_product_by_barcode("1234")
    items = [{"product_id": product.id, "quantity": 3, "unit_price": product.price}]
    
    sale = pos.process_checkout(items, payment_method="Tarjeta")
    
    assert sale.total_amount == 4.5
    assert sale.payment_method == "Tarjeta"
    assert len(sale.items) == 1
    assert sale.items[0].subtotal == 4.5
    
    # Verificar que el stock se descontó
    updated_product = inventory.get_product_by_barcode("1234")
    assert updated_product.stock == 7

def test_process_checkout_empty(session: Session):
    pos = PosService(session)
    
    with pytest.raises(ValueError, match="El carrito está vacío"):
        pos.process_checkout([])
