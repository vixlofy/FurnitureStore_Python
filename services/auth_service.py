from __future__ import annotations

import hashlib
from typing import Optional

from app.database import database
from app.models import User
from app.repository.user_repository import UserRepository


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class AuthService:
    def authenticate(self, username: str, password: str) -> Optional[User]:
        username = username.strip().lower()
        with database.session() as session:
            repo = UserRepository(session)
            user = repo.get_by_username(username)
            if not user or not user.is_active:
                return None
            if user.password_hash != _hash_password(password):
                return None
            return user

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

    def update_password(self, user_id: int, new_password: str) -> bool:
        with database.session() as session:
            repo = UserRepository(session)
            user = repo.get_by_id(user_id)
            if not user:
                return False
            user.password_hash = _hash_password(new_password)
            session.add(user)
            return True
