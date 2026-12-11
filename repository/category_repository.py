from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Category, Product
from .base import BaseRepository


class CategoryRepository(BaseRepository[Category]):
    model = Category

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def with_product_counts(self):
        stmt = (
            select(Category, func.count(Product.id))
            .outerjoin(Product, Product.category_id == Category.id)
            .group_by(Category.id)
            .order_by(Category.name)
        )
        return [(category, count) for category, count in self.session.execute(stmt).all()]
