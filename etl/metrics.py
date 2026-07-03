import pandas as pd
from .logger import logger

class MetricsCalculator:
    """
    Класс для расчета инженерных метрик эффективности 
    репозитория на базе векторных операций Pandas.
    """
    
    @staticmethod
    def show_repository_summary(df: pd.DataFrame):
        """Расчет и вывод верхнеуровневой статистики по репозиторию."""
        if df.empty:
            logger.warning(" Нет данных для расчета статистики репозитория")
            return

        total_commits = len(df)
        unique_authors = df['author_login'].nunique()
        
        date_min = df['commit_date'].min()
        date_max = df['commit_date'].max()
        days_range = (date_max - date_min).days + 1
        if days_range <= 0:
            days_range = 1

        avg_commits_per_day = round(total_commits / days_range, 2)

        print("\n" + "="*50)
        print(" СВОДНЫЙ ОТЧЕТ ПО РЕПОЗИТОРИЮ")
        print("="*50)
        print(f" Всего коммитов (без ботов): {total_commits}")
        print(f" Уникальных разработчиков:   {unique_authors}")
        print(f" Период истории:             {date_min.strftime('%Y-%m-%d')} -> {date_max.strftime('%Y-%m-%d')} ({days_range} дн.)")
        print(f" Активность (коммитов/день):  {avg_commits_per_day}")
        print("="*50)

    @staticmethod
    def show_top_authors(df: pd.DataFrame, top_n: int = 5):
        """Расчет и вывод топ-разработчиков по количеству коммитов."""
        if df.empty:
            return

        # Группируем данные и считаем коммиты за одно действие
        top_authors = df.groupby('author_login').size().reset_index(name='commits_count')
        top_authors = top_authors.sort_values(by='commits_count', ascending=False).head(top_n)

        print(f"\n ТОП-{top_n} АКТИВНЫХ РАЗРАБОТЧИКОВ:")
        print("-"*50)
        for idx, row in enumerate(top_authors.itertuples(), 1):
            print(f" {idx}. {row.author_login:<20} | Коммитов: {row.commits_count}")
        print("-"*50)

    @staticmethod
    def show_hourly_distribution(df: pd.DataFrame):
        """Расчет и вывод распределения активности по часам суток (тайм-зоны UTC)."""
        if df.empty:
            return

        df_hours = df.copy()
        df_hours['hour'] = df_hours['commit_date'].dt.hour
        
        hourly_counts = df_hours.groupby('hour').size().reindex(range(24), fill_value=0)

        peak_hour = hourly_counts.idxmax()
        peak_volume = hourly_counts.max()

        print("\nРАСПРЕДЕЛЕНИЕ АКТИВНОСТИ ПО ЧАСАМ (UTC):")
        print("-"*50)
        
        for hour in range(24):
            commits = hourly_counts[hour]
            bar = "*" * min(commits, 20)  # Ограничиваем длину строки в консоли
            if commits > 0:
                print(f"  {hour:02d}:00 | {commits:<4} {bar}")
                
        print("-"*50)
        print(f" Пик активности: в {peak_hour:02d}:00 ({peak_volume} комм.)")
        print("="*50 + "\n")
