from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


@dataclass
class DatabaseConfig:
    host: str
    port: int
    user: str
    password: str
    name: str

    @property
    def url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.name}"
        )


def load_database_config() -> DatabaseConfig:
    env_path = Path(".env")
    if env_path.exists():
        load_dotenv(env_path)

    return DatabaseConfig(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        user=os.getenv("DB_USER", "mebel"),
        password=os.getenv("DB_PASSWORD", "mebel_pass"),
        name=os.getenv("DB_NAME", "mebel_state"),
    )
