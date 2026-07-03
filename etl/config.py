import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Config:
    GITHUB_TOKEN: str
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str

    @classmethod
    def from_env(cls):
        return cls(
            GITHUB_TOKEN=os.getenv("GITHUB_TOKEN", ""),
            DB_HOST=os.getenv("DB_HOST", "localhost"),
            DB_PORT=int(os.getenv("DB_PORT", 5432)),
            DB_NAME=os.getenv("DB_NAME", "git_analytics"),
            DB_USER=os.getenv("DB_USER", "postgres"),
            DB_PASSWORD=os.getenv("DB_PASSWORD", "")
        )

    def validate(self):
        """Проверяет заполненность критических настроек."""
        if not self.GITHUB_TOKEN:
            raise ValueError("В файле .env отсутствует GITHUB_TOKEN")
