import sys
from sqlmodel import Session
from models.engine import engine
from models.schema import Product, User
from services.pos_service import PosService
from services.receipt_service import ReceiptService

def test_factura():
    with Session(engine) as session:
        pos_service = PosService(session)
        user = session.query(User).first()
        if not user:
            print("No users found.")
            return

        cart_items = [
            {
                "product_id": 1,
                "name": "Producto de Prueba",
                "quantity": 2.0,
                "unit_price": 1000.0,
                "subtotal": 2000.0
            }
        ]
        
        try:
            from models.schema import Sale
            from datetime import datetime
            sale = Sale(
                id=999,
                total_amount=2380.0,
                payment_method="Efectivo",
                user_id=1,
                timestamp=datetime.now()
            )
            
            # The issue seems to be generating the PDF
            ticket_path = ReceiptService.generate_txt_receipt(
                sale=sale,
                cart_items=cart_items,
                doc_type="Factura Electrónica",
                subtotal=2000.0,
                iva=380.0,
                discount=0.0
            )
            print("Result:", ticket_path)
            
        except Exception as e:
            import traceback
            print(f"Exception creating sale: {e}\n{traceback.format_exc()}")

if __name__ == "__main__":
    test_factura()
