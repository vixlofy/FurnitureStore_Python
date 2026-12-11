from typing import List, Optional, Tuple

from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from app.models import Category, Product, Supplier
from .base import BaseRepository


class ProductRepository(BaseRepository[Product]):
    model = Product

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def list_with_relations(self) -> List[Product]:
        stmt = select(Product).options(joinedload(Product.category), joinedload(Product.supplier)).order_by(Product.name)
        return list(self.session.execute(stmt).scalars().all())

    def find_by_sku(self, sku: str) -> Optional[Product]:
        stmt = select(Product).where(Product.sku == sku).limit(1)
        return self.session.execute(stmt).scalars().first()

    def search(self, query: str) -> List[Product]:
        like_query = f"%{query.lower()}%"
        stmt = (
            select(Product)
            .options(joinedload(Product.category), joinedload(Product.supplier))
            .where(
                (Product.name.ilike(like_query))
                | (Product.description.ilike(like_query))
                | (Product.sku.ilike(like_query))
            )
            .order_by(Product.name)
        )
        return list(self.session.execute(stmt).scalars().all())

    def adjust_stock(self, product_id: int, delta: int) -> None:
        stmt = (
            update(Product)
            .where(Product.id == product_id)
            .values(stock_quantity=Product.stock_quantity + delta)
        )
        self.session.execute(stmt)

    def low_stock(self, limit: int = 5) -> List[Product]:
        stmt = (
            select(Product)
            .options(joinedload(Product.category))
            .where(Product.stock_quantity <= Product.min_stock_level)
            .order_by(Product.stock_quantity.asc(), Product.name.asc())
            .limit(limit)
        )
        return list(self.session.execute(stmt).scalars().all())
