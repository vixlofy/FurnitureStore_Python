from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import InventoryMovement, Product
from .base import BaseRepository


class InventoryMovementRepository(BaseRepository[InventoryMovement]):
    model = InventoryMovement

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def list_recent(self, limit: int = 50) -> List[InventoryMovement]:
        stmt = (
            select(InventoryMovement)
            .options(joinedload(InventoryMovement.product))
            .order_by(InventoryMovement.created_at.desc())
            .limit(limit)
        )
        return list(self.session.execute(stmt).scalars().all())
