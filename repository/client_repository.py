from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Client
from .base import BaseRepository


class ClientRepository(BaseRepository[Client]):
    model = Client

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def search(self, query: str) -> List[Client]:
        like_query = f"%{query.lower()}%"
        stmt = (
            select(Client)
            .where(
                (Client.name.ilike(like_query))
                | (Client.email.ilike(like_query))
                | (Client.phone.ilike(like_query))
            )
            .order_by(Client.name)
        )
        return list(self.session.execute(stmt).scalars().all())

    def get_by_name(self, name: str) -> Optional[Client]:
        stmt = select(Client).where(Client.name == name)
        return self.session.execute(stmt).scalars().first()
