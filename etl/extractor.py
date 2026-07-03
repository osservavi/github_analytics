from typing import Optional
import requests
import pandas as pd
from .logger import logger

class GitHubExtractor:
    """
    Класс для выгрузки данных о коммитах через GitHub API 
    и их первичной фильтрации.
    """
    def __init__(self, token: str):
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.base_url = "https://api.github.com"


    def fetch_commits(self, repo: str, days_back: Optional[int] = None) -> pd.DataFrame:
        """
        Скачивает коммиты репозитория и возвращает Pandas DataFrame.
        
        :param repo: Репозиторий в формате "owner/repo_name" (например, "apache/superset")
        :param days_back: Глубина истории в днях (для инкрементальной загрузки)
        """
        url = f"{self.base_url}/repos/{repo}/commits"
        params = {"per_page": 100}
        
        if days_back:
            since_date = (pd.Timestamp.now() - pd.Timedelta(days=days_back)).isoformat()
            params["since"] = since_date
            logger.info(f" Сбор коммитов для {repo} начиная с {since_date}")
        else:
            logger.info(f" Полный сбор истории коммитов для {repo}")

        commits_list = []
        page = 1

        while True:
            params["page"] = page
            response = requests.get(url, headers=self.headers, params=params)
            
            if response.status_code != 200:
                logger.error(f" Ошибка GitHub API ({response.status_code}): {response.text}")
                break
                
            data = response.json()
            if not data:
                break

            for item in data:
                commit_info = item.get("commit", {})
                author_info = item.get("author") or {}
                
                author_login = author_info.get("login", "").lower()
                commit_author_name = commit_info.get("author", {}).get("name", "").lower()
                
                is_bot = (
                    "[bot]" in author_login or 
                    author_login == "web-flow" or 
                    "bot" in commit_author_name
                )
                
                if is_bot:
                    continue

                commits_list.append({
                    "sha": item.get("sha"),
                    "author_login": author_info.get("login"),
                    "author_name": commit_info.get("author", {}).get("name"),
                    "commit_date": commit_info.get("author", {}).get("date"),
                    "message": commit_info.get("message", "")
                })

            logger.info(f" Обработана страница {page}, собрано валидных коммитов: {len(commits_list)}")
            page += 1

        if not commits_list:
            return pd.DataFrame()
            
        df = pd.DataFrame(commits_list)
        df["commit_date"] = pd.to_datetime(df["commit_date"])
        
        return df
