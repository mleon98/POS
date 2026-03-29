from sqlmodel import Session, select
from models.schema import Customer

class CustomerService:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self):
        return self.session.exec(select(Customer)).all()

    def get_by_document(self, document_id: str):
        return self.session.exec(select(Customer).where(Customer.document_id == document_id)).first()

    def add_customer(self, document_id: str, name: str, email: str = None, phone: str = None):
        c = Customer(document_id=document_id, name=name, email=email, phone=phone)
        self.session.add(c)
        self.session.commit()
        self.session.refresh(c)
        return c

    def update_customer(self, customer_id: int, **kwargs):
        c = self.session.get(Customer, customer_id)
        if c:
            for k, v in kwargs.items():
                if hasattr(c, k):
                    setattr(c, k, v)
            self.session.add(c)
            self.session.commit()
            self.session.refresh(c)
        return c

    def delete_customer(self, customer_id: int):
        c = self.session.get(Customer, customer_id)
        if c:
            self.session.delete(c)
            self.session.commit()
