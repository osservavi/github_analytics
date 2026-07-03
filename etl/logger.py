import logging

# Настраиваем формат вывода логов
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.StreamHandler() # Выводим логи прямо в консоль
    ]
)

logger = logging.getLogger("ETL_Platform")
