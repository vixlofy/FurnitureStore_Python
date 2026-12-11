from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    Boolean,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String(80), unique=True, nullable=False)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    products = relationship("Product", back_populates="category", cascade="all, delete")

    def __repr__(self) -> str:
        return f"<Category {self.name}>"


class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    contact_name = Column(String(120))
    contact_email = Column(String(120))
    contact_phone = Column(String(40))
    address_line1 = Column(String(160))
    address_line2 = Column(String(160))
    city = Column(String(80))
    region = Column(String(80))
    postal_code = Column(String(20))
    country = Column(String(80))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    products = relationship("Product", back_populates="supplier")

    def __repr__(self) -> str:
        return f"<Supplier {self.name}>"


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True)
    name = Column(String(160), nullable=False)
    contact_person = Column(String(160))
    email = Column(String(160))
    phone = Column(String(40))
    city = Column(String(80))
    address_line1 = Column(String(160))
    address_line2 = Column(String(160))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    orders = relationship("SalesOrder", back_populates="client")

    def __repr__(self) -> str:
        return f"<Client {self.name}>"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    full_name = Column(String(160), nullable=False)
    password_hash = Column(String(128), nullable=False)
    role = Column(String(40), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    def __repr__(self) -> str:
        return f"<User {self.username} ({self.role})>"


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    sku = Column(String(40), unique=True, nullable=False)
    name = Column(String(160), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id", ondelete="SET NULL"))
    cost_price = Column(Numeric(12, 2), nullable=False)
    retail_price = Column(Numeric(12, 2), nullable=False)
    stock_quantity = Column(Integer, nullable=False, default=0)
    min_stock_level = Column(Integer, nullable=False, default=0)
    status = Column(String(40), nullable=False, default="active")
    color = Column(String(60))
    material = Column(String(120))
    dimensions = Column(String(160))
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    category = relationship("Category", back_populates="products")
    supplier = relationship("Supplier", back_populates="products")
    movements = relationship("InventoryMovement", back_populates="product", cascade="all, delete-orphan")
    order_items = relationship("SalesOrderItem", back_populates="product")

    def __repr__(self) -> str:
        return f"<Product {self.sku} - {self.name}>"


class InventoryMovement(Base):
    __tablename__ = "inventory_movements"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    movement_type = Column(String(20), nullable=False)
    quantity_change = Column(Integer, nullable=False)
    reference = Column(String(120))
    note = Column(Text)
    performed_by = Column(String(120))
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    product = relationship("Product", back_populates="movements")

    __table_args__ = (
        CheckConstraint("movement_type IN ('stock_in', 'stock_out', 'adjustment')", name="movement_type_valid"),
    )


class SalesOrder(Base):
    __tablename__ = "sales_orders"

    id = Column(Integer, primary_key=True)
    order_number = Column(String(40), unique=True, nullable=False)
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="SET NULL"))
    customer_name = Column(String(160), nullable=False)
    status = Column(String(40), nullable=False, default="pending")
    order_date = Column(Date, nullable=False, default=datetime.utcnow)
    fulfilled_date = Column(Date)
    total_amount = Column(Numeric(12, 2), nullable=False, default=0)
    delivery_address = Column(Text)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    items = relationship("SalesOrderItem", back_populates="order", cascade="all, delete-orphan")
    client = relationship("Client", back_populates="orders")

    def __repr__(self) -> str:
        return f"<SalesOrder {self.order_number}>"


class SalesOrderItem(Base):
    __tablename__ = "sales_order_items"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("sales_orders.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="RESTRICT"), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(12, 2), nullable=False)
    discount_pct = Column(Numeric(5, 2), nullable=False, default=0)

    order = relationship("SalesOrder", back_populates="items")
    product = relationship("Product", back_populates="order_items")
