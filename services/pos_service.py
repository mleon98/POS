from sqlmodel import Session
from models.schema import Product, Sale, SaleItem
from services.inventory_service import InventoryService

class PosService:
    def __init__(self, session: Session):
        self.session = session
        self.inventory_service = InventoryService(session)

    def process_checkout(self, items: list[dict], payment_method: str = "Efectivo", customer_id: int = None, user_id: int = None, document_type: str = "Boleta Exenta") -> Sale:
        if not items:
            raise ValueError("El carrito está vacío.")

        sale = Sale(payment_method=payment_method, total_amount=0.0, customer_id=customer_id, user_id=user_id, document_type=document_type)
        
        total_amount = 0.0
        sale_items = []
        
        for item_data in items:
            product = self.session.get(Product, item_data["product_id"])
            if not product:
                raise ValueError(f"Producto con ID {item_data['product_id']} no encontrado.")
                
            qty = item_data["quantity"]
            subtotal = qty * item_data["unit_price"]
            total_amount += subtotal
            
            # Decrease stock
            self.inventory_service.update_stock(product.id, -int(qty))
            
            sale_item = SaleItem(
                product_id=product.id,
                quantity=qty,
                unit_price=item_data["unit_price"],
                subtotal=subtotal
            )
            sale_items.append(sale_item)

        sale.total_amount = total_amount
        sale.items = sale_items
        
        self.session.add(sale)
        self.session.commit()
        self.session.refresh(sale)
        
        return sale
