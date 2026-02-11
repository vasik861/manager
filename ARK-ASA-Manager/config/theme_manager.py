"""Менеджер тем оформления приложения"""
import json
from pathlib import Path

class ThemeManager:
    def __init__(self):
        self.config_dir = Path.home() / "ARK-ASA-Manager"
        self.config_dir.mkdir(exist_ok=True)
        self.theme_file = self.config_dir / "theme.json"
        self.current_theme = self._load_theme()
    
    def _load_theme(self):
        """Загрузить текущую тему из файла"""
        default = {
            "name": "light",
            "colors": {
                "bg_primary": "#f0f2f5",
                "bg_secondary": "#ffffff",
                "bg_tertiary": "#e9ecef",
                "text_primary": "#2c3e50",
                "text_secondary": "#7f8c8d",
                "accent_green": "#2ecc71",
                "accent_red": "#e74c3c",
                "accent_orange": "#f39c12",
                "accent_blue": "#3498db",
                "accent_purple": "#9b59b6",
                "border": "#dce0e4",
                "card_bg": "#ffffff",
                "status_running": "#27ae60",
                "status_stopped": "#f39c12",
                "status_error": "#e74c3c"
            }
        }
        
        if self.theme_file.exists():
            try:
                with open(self.theme_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return default
        else:
            self._save_theme(default)
            return default
    
    def _save_theme(self, theme):
        """Сохранить тему в файл"""
        with open(self.theme_file, 'w', encoding='utf-8') as f:
            json.dump(theme, f, indent=2)
        self.current_theme = theme
    
    def toggle_theme(self):
        """Переключить между светлой и темной темой"""
        if self.current_theme["name"] == "light":
            self.set_dark_theme()
        else:
            self.set_light_theme()
    
    def set_light_theme(self):
        """Установить светлую тему"""
        theme = {
            "name": "light",
            "colors": {
                "bg_primary": "#f0f2f5",
                "bg_secondary": "#ffffff",
                "bg_tertiary": "#e9ecef",
                "text_primary": "#2c3e50",
                "text_secondary": "#7f8c8d",
                "accent_green": "#2ecc71",
                "accent_red": "#e74c3c",
                "accent_orange": "#f39c12",
                "accent_blue": "#3498db",
                "accent_purple": "#9b59b6",
                "border": "#dce0e4",
                "card_bg": "#ffffff",
                "status_running": "#27ae60",
                "status_stopped": "#f39c12",
                "status_error": "#e74c3c"
            }
        }
        self._save_theme(theme)
        return theme
    
    def set_dark_theme(self):
        """Установить темную тему"""
        theme = {
            "name": "dark",
            "colors": {
                "bg_primary": "#1a1b1e",
                "bg_secondary": "#242529",
                "bg_tertiary": "#2c2d31",
                "text_primary": "#e4e6eb",
                "text_secondary": "#b0b3b8",
                "accent_green": "#34c759",
                "accent_red": "#ff3b30",
                "accent_orange": "#ff9500",
                "accent_blue": "#0a84ff",
                "accent_purple": "#bf5af2",
                "border": "#3a3b3f",
                "card_bg": "#242529",
                "status_running": "#34c759",
                "status_stopped": "#ff9500",
                "status_error": "#ff3b30"
            }
        }
        self._save_theme(theme)
        return theme
    
    def get_color(self, key):
        """Получить цвет по ключу"""
        return self.current_theme["colors"].get(key, "#2c3e50")