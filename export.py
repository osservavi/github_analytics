import sqlite3
import pandas as pd
from etl.logger import logger

def main():
    logger.info("Начало экспорта данных из SQLite в CSV...")
    
    # Подключаемся к локальной базе данных
    conn = sqlite3.connect('git_analytics.db')
    
    try:
        # Считываем всю таблицу в Pandas DataFrame
        df = pd.read_sql_query('SELECT * FROM staging_commits', conn)
        
        if df.empty:
            logger.warning("Таблица staging_commits пуста. Нечего экспортировать.")
            return
            
        # Сохраняем в CSV файл в корне проекта
        output_file = 'commits_data.csv'
        df.to_csv(output_file, index=False, encoding='utf-8')
        
        logger.info(f"Успешно экспортировано {len(df)} строк в файл: {output_file}")
        
    except Exception as e:
        logger.error(f"Ошибка при экспорте: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
