from sqlmodel import Session, select
from datetime import datetime, timezone
from models.schema import Purchase, PurchaseItem, Product, CompanyConfig

class PurchaseService:
    def __init__(self, session: Session):
        self.session = session

    def process_purchase(self, cart_items: list[dict], supplier_id: int, user_id: int, document_type: str, document_number: str) -> Purchase:
        if not cart_items:
            raise ValueError("El carro de compras está vacío")
            
        config = self.session.exec(select(CompanyConfig)).first()
        margin_multiplier = 1.0 + ((config.default_margin if config else 30.0) / 100.0)

        total_amount = sum(item['subtotal'] for item in cart_items)

        purchase = Purchase(
            timestamp=datetime.now(timezone.utc),
            total_amount=total_amount,
            document_type=document_type,
            document_number=document_number,
            supplier_id=supplier_id,
            user_id=user_id
        )
        self.session.add(purchase)
        self.session.flush() # Para obtener el ID

        for item_data in cart_items:
            product = self.session.get(Product, item_data["product_id"])
            if not product:
                raise ValueError(f"Producto con ID {item_data['product_id']} no encontrado")

            # 1. Registrar item de la compra
            purchase_item = PurchaseItem(
                purchase_id=purchase.id,
                product_id=product.id,
                quantity=item_data["quantity"],
                unit_cost=item_data["unit_cost"],
                subtotal=item_data["subtotal"]
            )
            self.session.add(purchase_item)

            # 2. Actualizar Inventario (sumar stock)
            product.stock += int(item_data["quantity"])

            # 3. Actualizar Precio de Venta Automáticamente
            # El nuevo precio se calcula basado en el costo unitario + margen
            new_price = item_data["unit_cost"] * margin_multiplier
            # Opcional: Redondear a decena más cercana o evitar que baje el precio si no se desea.
            # Aquí lo forzamos a actualizar según la regla indicada.
            product.price = new_price

            self.session.add(product)

        self.session.commit()
        self.session.refresh(purchase)
        return purchase

    def get_purchases(self):
        return self.session.exec(select(Purchase).order_by(Purchase.timestamp.desc())).all()
