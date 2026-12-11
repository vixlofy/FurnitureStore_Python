from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from .base import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def get_by_username(self, username: str) -> Optional[User]:
        stmt = select(User).where(User.username == username)
        return self.session.execute(stmt).scalars().first()

    def list_active(self) -> List[User]:
        stmt = select(User).where(User.is_active.is_(True)).order_by(User.username)
        return list(self.session.execute(stmt).scalars().all())
