from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from sqlalchemy import func, select

from app.database import database
from app.models import (
    Category,
    InventoryMovement,
    Product,
    SalesOrder,
    SalesOrderItem,
    Supplier,
)
from app.repository.category_repository import CategoryRepository
from app.repository.inventory_repository import InventoryMovementRepository
from app.repository.order_repository import SalesOrderRepository
from app.repository.product_repository import ProductRepository
from app.repository.supplier_repository import SupplierRepository


@dataclass
class MovementPayload:
    product_id: int
    movement_type: str
    quantity_change: int
    reference: str
    note: str
    performed_by: str


class InventoryService:
    def list_products(self) -> List[Product]:
        with database.session() as session:
            repo = ProductRepository(session)
            return repo.list_with_relations()

    def search_products(self, query: str) -> List[Product]:
        with database.session() as session:
            repo = ProductRepository(session)
            return repo.search(query)

    def get_product(self, product_id: int) -> Optional[Product]:
        with database.session() as session:
            repo = ProductRepository(session)
            return repo.get_by_id(product_id)

    def create_product(self, payload: Dict) -> Product:
        with database.session() as session:
            repo = ProductRepository(session)
            product = Product(**payload)
            session.add(product)
            session.flush()
            return product

    def update_product(self, product_id: int, payload: Dict) -> Optional[Product]:
        with database.session() as session:
            repo = ProductRepository(session)
            product = repo.get_by_id(product_id)
            if not product:
                return None
            for key, value in payload.items():
                setattr(product, key, value)
            product.updated_at = datetime.utcnow()
            session.add(product)
            return product

    def delete_product(self, product_id: int) -> bool:
        with database.session() as session:
            repo = ProductRepository(session)
            product = repo.get_by_id(product_id)
            if not product:
                return False
            repo.delete(product)
            return True

    def list_categories(self) -> List[Category]:
        with database.session() as session:
            repo = CategoryRepository(session)
            return repo.list_all()

    def create_category(self, payload: Dict) -> Category:
        with database.session() as session:
            category = Category(**payload)
            session.add(category)
            session.flush()
            return category

    def update_category(self, category_id: int, payload: Dict) -> Optional[Category]:
        with database.session() as session:
            repo = CategoryRepository(session)
            category = repo.get_by_id(category_id)
            if not category:
                return None
            for key, value in payload.items():
                setattr(category, key, value)
            session.add(category)
            return category

    def delete_category(self, category_id: int) -> bool:
        with database.session() as session:
            repo = CategoryRepository(session)
            category = repo.get_by_id(category_id)
            if not category:
                return False
            repo.delete(category)
            return True

    def list_suppliers(self) -> List[Supplier]:
        with database.session() as session:
            repo = SupplierRepository(session)
            return repo.list_all()

    def create_supplier(self, payload: Dict) -> Supplier:
        with database.session() as session:
            supplier = Supplier(**payload)
            session.add(supplier)
            session.flush()
            return supplier

    def update_supplier(self, supplier_id: int, payload: Dict) -> Optional[Supplier]:
        with database.session() as session:
            repo = SupplierRepository(session)
            supplier = repo.get_by_id(supplier_id)
            if not supplier:
                return None
            for key, value in payload.items():
                setattr(supplier, key, value)
            session.add(supplier)
            return supplier

    def delete_supplier(self, supplier_id: int) -> bool:
        with database.session() as session:
            repo = SupplierRepository(session)
            supplier = repo.get_by_id(supplier_id)
            if not supplier:
                return False
            repo.delete(supplier)
            return True

    def record_movement(self, payload: MovementPayload) -> InventoryMovement:
        with database.session() as session:
            repo = ProductRepository(session)
            repo.adjust_stock(payload.product_id, payload.quantity_change)
            movement = InventoryMovement(**asdict(payload))
            session.add(movement)
            session.flush()
            return movement

    def recent_movements(self, limit: int = 20) -> List[InventoryMovement]:
        with database.session() as session:
            repo = InventoryMovementRepository(session)
            return repo.list_recent(limit)

    def list_orders(self) -> List[SalesOrder]:
        with database.session() as session:
            repo = SalesOrderRepository(session)
            return repo.list_with_items()

    def recent_orders(self, limit: int = 5) -> List[SalesOrder]:
        with database.session() as session:
            repo = SalesOrderRepository(session)
            return repo.recent(limit)

    def low_stock_products(self, limit: int = 5) -> List[Product]:
        with database.session() as session:
            repo = ProductRepository(session)
            return repo.low_stock(limit)

    def dashboard_metrics(self) -> Dict[str, int]:
        with database.session() as session:
            total_products = session.execute(select(func.count(Product.id))).scalar_one()
            low_stock = session.execute(
                select(func.count(Product.id)).where(Product.stock_quantity <= Product.min_stock_level)
            ).scalar_one()
            total_orders = session.execute(select(func.count(SalesOrder.id))).scalar_one()
            total_suppliers = session.execute(select(func.count(Supplier.id))).scalar_one()
            return {
                "total_products": total_products,
                "low_stock": low_stock,
                "total_orders": total_orders,
                "total_suppliers": total_suppliers,
            }
