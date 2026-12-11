from sqlalchemy.orm import Session

from app.models import Supplier
from .base import BaseRepository


class SupplierRepository(BaseRepository[Supplier]):
    model = Supplier

    def __init__(self, session: Session) -> None:
        super().__init__(session)
