from typing import Generic, List, Optional, Type, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

T = TypeVar("T")


class BaseRepository(Generic[T]):
    model: Type[T]

    def __init__(self, session: Optional[Session] = None) -> None:
        self._session = session

    @property
    def session(self) -> Session:
        if self._session is None:
            raise RuntimeError("Session is not provided for repository operation.")
        return self._session

    def list_all(self) -> List[T]:
        stmt = select(self.model).order_by(self.model.id)
        return list(self.session.execute(stmt).scalars().all())

    def get_by_id(self, record_id: int) -> Optional[T]:
        return self.session.get(self.model, record_id)

    def add(self, entity: T) -> T:
        self.session.add(entity)
        return entity

    def delete(self, entity: T) -> None:
        self.session.delete(entity)
