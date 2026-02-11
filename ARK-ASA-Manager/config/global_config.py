"""Глобальные настройки приложения"""
from pathlib import Path
import json

class GlobalConfig:
    def __init__(self):
        self.config_dir = Path.home() / "ARK-ASA-Manager"
        self.config_dir.mkdir(exist_ok=True)
        self.config_path = self.config_dir / "global_config.json"
        self.config = self._load_config()
    
    def _load_config(self):
        """Загрузить глобальные настройки из файла"""
        default = {
            "steamcmd_path": str(Path.home() / "steamcmd"),
            "default_server_path": str(Path.home() / "ARK-Servers"),
            "last_used_profile": "Server1"
        }
        
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    saved = json.load(f)
                    default.update(saved)
            except:
                pass
        
        self._save_config(default)
        return default
    
    def _save_config(self, config):
        """Сохранить глобальные настройки в файл"""
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
    
    @property
    def steamcmd_path(self):
        """Путь к папке SteamCMD"""
        return self.config["steamcmd_path"]
    
    @property
    def default_server_path(self):
        """Путь по умолчанию для установки серверов"""
        return self.config["default_server_path"]
    
    @property
    def last_used_profile(self):
        """Последний использованный профиль"""
        return self.config["last_used_profile"]
    
    def update(self, key, value):
        """Обновить глобальную настройку"""
        self.config[key] = value
        self._save_config(self.config)
    
    def set_steamcmd_path(self, path):
        """Установить путь к SteamCMD"""
        self.update("steamcmd_path", str(path))
    
    def set_default_server_path(self, path):
        """Установить путь по умолчанию для серверов"""
        self.update("default_server_path", str(path))