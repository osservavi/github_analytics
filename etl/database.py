import sqlite3
import pandas as pd
from .config import Config
from .logger import logger

class DatabaseManager:
    """
    Класс для управления подключением к SQLite 
    и пакетного сохранения DataFrame.
    """
    def __init__(self, config: Config):
        self.config = config
        # База данных будет храниться в одном локальном файле
        self.db_path = "git_analytics.db"

    def _get_connection(self):
        """Возвращает подключение к файлу SQLite."""
        return sqlite3.connect(self.db_path)

    def init_db(self):
        """Создает таблицы в SQLite, если они не существуют."""
        create_table_query = """
        CREATE TABLE IF NOT EXISTS staging_commits (
            sha TEXT PRIMARY KEY,
            author_login TEXT,
            author_name TEXT,
            commit_date TEXT,
            message TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(create_table_query)
                conn.commit()
            logger.info(" Таблица staging_commits проверена/создана в SQLite")
        except Exception as e:
            logger.error(f" Ошибка инициализации SQLite: {e}")
            raise

    def load_commits(self, df: pd.DataFrame, batch_size: int = 1000):
        """Пакетно загружает коммиты из DataFrame в SQLite."""
        if df.empty:
            logger.warning(" DataFrame пуст, загрузка в БД отменена")
            return

        # Подготавливаем запрос с поддержкой UPSERT для SQLite (строка конфликта слегка отличается от Postgres)
        insert_query = """
        INSERT INTO staging_commits (sha, author_login, author_name, commit_date, message)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(sha) DO UPDATE SET
            author_login = EXCLUDED.author_login,
            author_name = EXCLUDED.author_name,
            commit_date = EXCLUDED.commit_date,
            message = EXCLUDED.message,
            updated_at = CURRENT_TIMESTAMP;
        """

        df_copy = df.copy()
        df_copy['commit_date'] = df_copy['commit_date'].dt.strftime('%Y-%m-%d %H:%M:%S')
        
        data_to_insert = list(df_copy[['sha', 'author_login', 'author_name', 'commit_date', 'message']].itertuples(index=False, name=None))

        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                # В SQLite метод executemany встроен и работает пакетно "из коробки"
                cursor.executemany(insert_query, data_to_insert)
                conn.commit()
            logger.info(f" Успешно загружено/обновлено коммитов в SQLite: {len(data_to_insert)}")
        except Exception as e:
            logger.error(f" Ошибка пакетной загрузки в SQLite: {e}")
            raise
