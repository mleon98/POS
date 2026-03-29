from typing import Optional, List
from datetime import datetime, timezone
from sqlmodel import Field, SQLModel, Relationship

class CompanyConfig(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(default="Mi Empresa Genérica SPA")
    rut: str = Field(default="77.777.777-7")
    phone: str = Field(default="+56 9 0000 0000")
    address: str = Field(default="Av. Providencia 123, Santiago")
    email: str = Field(default="contacto@empresa.cl")
    iva_rate: float = Field(default=19.0)
    default_margin: float = Field(default=30.0) # Margen de ganancia porcentual por defecto para nuevos ingresos

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    password: str # En producción usaríamos un hash, aquí usamos texto para simplicidad del piloto
    role: str = Field(default="Cajero") # "Administrador" o "Cajero"
    name: str

    sales: List["Sale"] = Relationship(back_populates="user")
    purchases: List["Purchase"] = Relationship(back_populates="user")

class Supplier(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    document_id: str = Field(unique=True, index=True) # RUT Proveedor
    name: str
    contact_person: Optional[str] = Field(default=None)
    email: Optional[str] = Field(default=None)
    phone: Optional[str] = Field(default=None)
    address: Optional[str] = Field(default=None)

    purchases: List["Purchase"] = Relationship(back_populates="supplier")

class Customer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    document_id: str = Field(unique=True, index=True) # RUT/DNI/CI
    name: str
    email: Optional[str] = Field(default=None)
    phone: Optional[str] = Field(default=None)

    sales: List["Sale"] = Relationship(back_populates="customer")

class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    barcode: str = Field(unique=True, index=True)
    name: str = Field(index=True)
    cost: float = Field(default=0.0)
    price: float
    stock: int = Field(default=0)
    category: Optional[str] = Field(default=None)
    
    sale_items: List["SaleItem"] = Relationship(back_populates="product")
    purchase_items: List["PurchaseItem"] = Relationship(back_populates="product")

class SaleItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sale_id: Optional[int] = Field(default=None, foreign_key="sale.id")
    product_id: Optional[int] = Field(default=None, foreign_key="product.id")
    quantity: float = Field(default=1.0)
    unit_price: float
    subtotal: float

    sale: Optional["Sale"] = Relationship(back_populates="items")
    product: Optional[Product] = Relationship(back_populates="sale_items")

class PurchaseItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    purchase_id: Optional[int] = Field(default=None, foreign_key="purchase.id")
    product_id: Optional[int] = Field(default=None, foreign_key="product.id")
    quantity: float = Field(default=1.0)
    unit_cost: float
    subtotal: float

    purchase: Optional["Purchase"] = Relationship(back_populates="items")
    product: Optional[Product] = Relationship(back_populates="purchase_items")

class Sale(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=lambda: datetime.now())
    total_amount: float = Field(default=0.0)
    payment_method: str = Field(default="Efectivo")
    document_type: str = Field(default="Boleta Exenta")
    
    customer_id: Optional[int] = Field(default=None, foreign_key="customer.id")
    user_id: Optional[int] = Field(default=None, foreign_key="user.id")

    items: List[SaleItem] = Relationship(back_populates="sale")
    customer: Optional[Customer] = Relationship(back_populates="sales")
    user: Optional[User] = Relationship(back_populates="sales")

class Purchase(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=lambda: datetime.now())
    total_amount: float = Field(default=0.0)
    document_type: str = Field(default="Factura de Compra")
    document_number: str = Field(default="")
    
    supplier_id: Optional[int] = Field(default=None, foreign_key="supplier.id")
    user_id: Optional[int] = Field(default=None, foreign_key="user.id")

    items: List[PurchaseItem] = Relationship(back_populates="purchase")
    supplier: Optional[Supplier] = Relationship(back_populates="purchases")
    user: Optional[User] = Relationship(back_populates="purchases")
