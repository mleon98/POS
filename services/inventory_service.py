from sqlmodel import Session, select
from models.schema import Product

class InventoryService:
    def __init__(self, session: Session):
        self.session = session

    def get_product_by_barcode(self, barcode: str) -> Product | None:
        statement = select(Product).where(Product.barcode == barcode)
        return self.session.exec(statement).first()

    def update_stock(self, product_id: int, quantity_change: int) -> Product:
        product = self.session.get(Product, product_id)
        if not product:
            raise ValueError(f"Producto con ID {product_id} no encontrado.")
        
        if product.stock + quantity_change < 0:
            raise ValueError(f"Stock insuficiente para {product.name}.")
            
        product.stock += quantity_change
        self.session.add(product)
        self.session.commit()
        self.session.refresh(product)
        return product
