from __future__ import annotations

from typing import List, Optional

from app.database import database
from app.models import Client
from app.repository.client_repository import ClientRepository


class ClientService:
    def list_clients(self) -> List[Client]:
        with database.session() as session:
            repo = ClientRepository(session)
            return repo.list_all()

    def search(self, query: str) -> List[Client]:
        with database.session() as session:
            repo = ClientRepository(session)
            return repo.search(query)

    def create_client(self, payload: dict) -> Client:
        with database.session() as session:
            client = Client(**payload)
            session.add(client)
            session.flush()
            return client

    def update_client(self, client_id: int, payload: dict) -> Optional[Client]:
        with database.session() as session:
            repo = ClientRepository(session)
            client = repo.get_by_id(client_id)
            if not client:
                return None
            for key, value in payload.items():
                setattr(client, key, value)
            session.add(client)
            return client

    def delete_client(self, client_id: int) -> bool:
        with database.session() as session:
            repo = ClientRepository(session)
            client = repo.get_by_id(client_id)
            if not client:
                return False
            repo.delete(client)
            return True
