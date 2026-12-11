from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.exc import InterfaceError, OperationalError, SQLAlchemyError

from .config import load_database_config
from .exceptions import DatabaseConnectionError


class Database:
    def __init__(self) -> None:
        config = load_database_config()
        self._engine = create_engine(config.url, echo=False, future=True)
        self._session_factory = sessionmaker(bind=self._engine, autoflush=False, expire_on_commit=False)

    @property
    def engine(self):
        return self._engine

    @contextmanager
    def session(self) -> Session:
        def _connection_error() -> DatabaseConnectionError:
            return DatabaseConnectionError(
                "Не удалось подключиться к базе данных. "
                "Убедитесь, что PostgreSQL запущен и параметры подключения в .env корректны."
            )

        try:
            session: Session = self._session_factory()
        except (OperationalError, InterfaceError) as exc:
            raise _connection_error() from exc
        except SQLAlchemyError:
            raise
        try:
            yield session
            session.commit()
        except (OperationalError, InterfaceError) as exc:
            session.rollback()
            raise _connection_error() from exc
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


database = Database()
