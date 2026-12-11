from __future__ import annotations

from typing import List, Optional

from app.database import database
from app.models import User
from app.repository.user_repository import UserRepository
from .auth_service import _hash_password


class UserService:
    def list_users(self) -> List[User]:
        with database.session() as session:
            repo = UserRepository(session)
            return repo.list_all()

    def list_active_users(self) -> List[User]:
        with database.session() as session:
            repo = UserRepository(session)
            return repo.list_active()

    def update_user(
        self,
        user_id: int,
        *,
        full_name: Optional[str] = None,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> Optional[User]:
        with database.session() as session:
            repo = UserRepository(session)
            user = repo.get_by_id(user_id)
            if not user:
                return None
            if full_name is not None:
                user.full_name = full_name.strip()
            if role is not None:
                user.role = role
            if is_active is not None:
                user.is_active = is_active
            session.add(user)
            return user

    def reset_password(self, user_id: int, new_password: str) -> bool:
        with database.session() as session:
            repo = UserRepository(session)
            user = repo.get_by_id(user_id)
            if not user:
                return False
            user.password_hash = _hash_password(new_password)
            session.add(user)
            return True

    def create_user(self, username: str, full_name: str, password: str, role: str) -> User:
        with database.session() as session:
            repo = UserRepository(session)
            user = User(
                username=username.strip().lower(),
                full_name=full_name.strip(),
                password_hash=_hash_password(password),
                role=role,
                is_active=True,
            )
            session.add(user)
            session.flush()
            return user
