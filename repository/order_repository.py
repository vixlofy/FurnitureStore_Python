from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import SalesOrder, SalesOrderItem
from .base import BaseRepository


class SalesOrderRepository(BaseRepository[SalesOrder]):
    model = SalesOrder

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def list_with_items(self) -> List[SalesOrder]:
        stmt = (
            select(SalesOrder)
            .options(
                joinedload(SalesOrder.client),
                joinedload(SalesOrder.items).joinedload(SalesOrderItem.product),
            )
            .order_by(SalesOrder.order_date.desc())
        )
        return list(self.session.execute(stmt).unique().scalars().all())

    def recent(self, limit: int = 5) -> List[SalesOrder]:
        stmt = (
            select(SalesOrder)
            .options(
                joinedload(SalesOrder.client),
                joinedload(SalesOrder.items).joinedload(SalesOrderItem.product),
            )
            .order_by(SalesOrder.order_date.desc(), SalesOrder.id.desc())
            .limit(limit)
        )
        return list(self.session.execute(stmt).unique().scalars().all())
