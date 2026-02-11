"""Профиль одного сервера"""
import json
from pathlib import Path
from utils.helpers import ensure_dir
from config.global_config import GlobalConfig

class ServerProfile:
    def __init__(self, name: str = "Server1"):
        self.name = name
        self.config_dir = ensure_dir(Path.home() / "ARK-ASA-Manager" / "profiles")
        self.profile_path = self.config_dir / f"{name}.json"
        self.settings = self._load_defaults()
        self._load()
    
    def _load_defaults(self) -> dict:
        """Загрузить настройки по умолчанию"""
        global_config = GlobalConfig()
        return {
            "name": self.name,
            "server_path": str(Path(global_config.default_server_path) / self.name),
            "rcon_port": 27020,
            "rcon_password": "adminpassword",
            "query_port": 27015,
            "server_port": 7777,
            "max_players": 70,
            "is_active": True,
            "is_cluster_node": False,
            "cluster_id": "",
            "alt_save_directory_name": self.name
        }
    
    def _load(self):
        """Загрузить сохранённые настройки"""
        if self.profile_path.exists():
            try:
                with open(self.profile_path, 'r', encoding='utf-8') as f:
                    self.settings.update(json.load(f))
                self.name = self.settings["name"]
            except:
                pass
    
    def save(self):
        """Сохранить профиль в файл"""
        with open(self.profile_path, 'w', encoding='utf-8') as f:
            json.dump(self.settings, f, indent=2, ensure_ascii=False)
    
    @property
    def server_path(self) -> str:
        """Путь к папке сервера"""
        return self.settings["server_path"]
    
    @server_path.setter
    def server_path(self, path: str):
        """Установить путь к папке сервера"""
        self.settings["server_path"] = path
    
    @property
    def exe_path(self) -> Path:
        """Путь к исполняемому файлу сервера"""
        return Path(self.server_path) / "ShooterGame" / "Binaries" / "Win64" / "ArkAscendedServer.exe"
    
    @property
    def is_installed(self) -> bool:
        """Проверить, установлен ли сервер"""
        return self.exe_path.exists()
    
    @property
    def rcon_port(self) -> int:
        return self.settings["rcon_port"]
    
    @property
    def rcon_password(self) -> str:
        return self.settings["rcon_password"]