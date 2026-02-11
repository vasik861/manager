"""Система логирования для сервера"""
import logging
from pathlib import Path
from datetime import datetime

class ServerLogger:
    def __init__(self, server_name: str, log_path: str = None):
        self.server_name = server_name
        self.log_dir = Path(log_path) if log_path else Path.home() / "ARK-ASA-Manager" / "logs"
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Создаем логгер
        self.logger = logging.getLogger(f"ark_server_{server_name}")
        self.logger.setLevel(logging.INFO)
        
        # Формат логов
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Файл логов (ротация по дням)
        log_file = self.log_dir / f"{server_name}_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        # Консольный вывод (только для отладки)
        # console_handler = logging.StreamHandler()
        # console_handler.setFormatter(formatter)
        # self.logger.addHandler(console_handler)
    
    def info(self, message: str):
        self.logger.info(message)
    
    def warning(self, message: str):
        self.logger.warning(message)
    
    def error(self, message: str):
        self.logger.error(message)
    
    def critical(self, message: str):
        self.logger.critical(message)
    
    def get_recent_logs(self, lines: int = 50) -> list[str]:
        """Получить последние N строк лога"""
        log_file = self.log_dir / f"{self.server_name}_{datetime.now().strftime('%Y%m%d')}.log"
        if not log_file.exists():
            return ["Лог файл ещё не создан"]
        
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                all_lines = f.readlines()
                return all_lines[-lines:]
        except Exception as e:
            return [f"Ошибка чтения лога: {str(e)}"]