from typing import List, Optional
from sqlmodel import Session, select
from models.schema import Supplier

class SupplierService:
    def __init__(self, session: Session):
        self.session = session

    def get_suppliers(self, search_term: str = "") -> List[Supplier]:
        query = select(Supplier)
        if search_term:
            search_pattern = f"%{search_term}%"
            query = query.where(
                (Supplier.name.ilike(search_pattern)) | 
                (Supplier.document_id.ilike(search_pattern))
            )
        return self.session.exec(query).all()

    def get_supplier_by_document_id(self, document_id: str) -> Optional[Supplier]:
        return self.session.exec(select(Supplier).where(Supplier.document_id == document_id)).first()

    def create_supplier(self, document_id: str, name: str, email: str = None, phone: str = None, contact_person: str = None, address: str = None) -> Supplier:
        existing = self.get_supplier_by_document_id(document_id)
        if existing:
            raise ValueError(f"Ya existe un proveedor con el RUT {document_id}")

        supplier = Supplier(
            document_id=document_id,
            name=name,
            email=email,
            phone=phone,
            contact_person=contact_person,
            address=address
        )
        self.session.add(supplier)
        self.session.commit()
        self.session.refresh(supplier)
        return supplier

    def update_supplier(self, supplier_id: int, **kwargs) -> Supplier:
        supplier = self.session.get(Supplier, supplier_id)
        if not supplier:
            raise ValueError("Proveedor no encontrado")

        for key, value in kwargs.items():
            if hasattr(supplier, key):
                setattr(supplier, key, value)

        self.session.commit()
        self.session.refresh(supplier)
        return supplier

    def delete_supplier(self, supplier_id: int):
        supplier = self.session.get(Supplier, supplier_id)
        if not supplier:
            raise ValueError("Proveedor no encontrado")

        if supplier.purchases:
            raise ValueError("No se puede eliminar un proveedor que tiene compras asociadas. Considere renombrarlo o desactivarlo.")

        self.session.delete(supplier)
        self.session.commit()
