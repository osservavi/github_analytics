#!/usr/bin/env python
import argparse
import sys
from etl.config import Config
from etl.extractor import GitHubExtractor
from etl.database import DatabaseManager
from etl.metrics import MetricsCalculator
from etl.logger import logger

def parse_arguments():
    """Парсинг аргументов командной строки для CLI-инструмента."""
    parser = argparse.ArgumentParser(
        description=" Efficiency Analysis Platform — ETL-инструмент аналитики Git-репозиториев.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования в терминале:
  python run.py --repo apache/superset           # Сбор данных за 30 дней и вывод аналитики
  python run.py --repo pandas-dev/pandas --days 90 # Глубокий сбор истории на 90 дней
  python run.py --repo tgbot-php/tgbot --batch 500 # Настройка размера пакета для БД
        """
    )
    
    parser.add_argument(
        '--repo',
        type=str,
        required=True,
        help='Репозиторий в формате "owner/repo_name" (например: "apache/superset")'
    )
    
    parser.add_argument(
        '--days',
        type=int,
        default=30,
        help='Глубина сбора истории коммитов в днях (по умолчанию: 30)'
    )
    
    parser.add_argument(
        '--batch',
        type=int,
        default=1000,
        help='Размер пакета (батча) для одновременной загрузки в PostgreSQL (по умолчанию: 1000)'
    )
    
    return parser.parse_args()

def main():
    # 1. Считываем настройки терминала
    args = parse_arguments()
    
    print("\n Инициализация ETL-процесса аналитики...")
    
    # 2. Загрузка и строгая валидация конфигурации
    config = Config.from_env()
    try:
        config.validate()
    except ValueError as e:
        logger.error(f" Ошибка конфигурации: {e}")
        logger.error("Заполните корректно параметры GITHUB_TOKEN и DB_PASSWORD в файле .env")
        sys.exit(1)
        
    # 3. Инициализация компонентов пайплайна
    extractor = GitHubExtractor(token=config.GITHUB_TOKEN)
    db_manager = DatabaseManager(config=config)
    
    try:
        # Проверяем и создаем таблицы в PostgreSQL, если скрипт запущен впервые
        db_manager.init_db()
        
        # --- STAGE 1: EXTRACT ---
        print(f"\n[1/3] Извлечение данных из GitHub API для: {args.repo}...")
        df_commits = extractor.fetch_commits(repo=args.repo, days_back=args.days)
        
        if df_commits.empty:
            logger.warning(" За указанный период коммитов не обнаружено. Пайплайн завершен.")
            sys.exit(0)
            
        # --- STAGE 2: LOAD ---
        print("\n[2/3] Пакетное сохранение данных в базу данных PostgreSQL...")
        db_manager.load_commits(df=df_commits, batch_size=args.batch)
        
        # --- STAGE 3: ANALYZE & METRICS ---
        print("\n[3/3] Расчет и формирование аналитических отчетов...")
        
        # Запускаем наши быстрые методы расчета метрик на Pandas
        MetricsCalculator.show_repository_summary(df=df_commits)
        MetricsCalculator.show_top_authors(df=df_commits, top_n=5)
        MetricsCalculator.show_hourly_distribution(df=df_commits)
        
        logger.info(" ETL-пайплайн и консольная аналитика успешно выполнены!")
        
    except KeyboardInterrupt:
        print("\n Процесс был экстренно прерван пользователем.")
        sys.exit(130)
    except Exception as e:
        logger.error(f" КРИТИЧЕСКАЯ ОШИБКА В РАБОТЕ ПАЙПЛАЙНА: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
