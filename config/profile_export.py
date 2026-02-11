"""Экспорт/импорт профилей в человекочитаемом формате"""
import json
import os
from pathlib import Path
from datetime import datetime
from config.profile import ServerProfile

class ProfileExporter:
    """Экспорт профиля в независимый от машины формат"""
    
    FORMAT_VERSION = "1.0"
    
    @staticmethod
    def export_profile(profile: ServerProfile, filepath: str) -> tuple[bool, str]:
        """Экспортировать профиль в JSON файл (без путей к папкам)"""
        try:
            # Отделяем машинно-зависимые данные от настроек сервера
            export_data = {
                "format_version": ProfileExporter.FORMAT_VERSION,
                "exported_at": datetime.now().isoformat(),
                "profile_name": profile.name,
                "server_settings": {
                    # Только настройки сервера (без путей!)
                    "name": profile.settings.get("name", profile.name),
                    "rcon_port": profile.settings.get("rcon_port", 27020),
                    "rcon_password": profile.settings.get("rcon_password", "adminpassword"),
                    "query_port": profile.settings.get("query_port", 27015),
                    "server_port": profile.settings.get("server_port", 7777),
                    "max_players": profile.settings.get("max_players", 70),
                    "server_password": profile.settings.get("server_password", ""),
                    "admin_password": profile.settings.get("admin_password", ""),
                    "difficulty": profile.settings.get("difficulty", 1.0),
                    "day_cycle_speed": profile.settings.get("day_cycle_speed", 1.0),
                    "player_damage_multiplier": profile.settings.get("player_damage_multiplier", 1.0),
                    "structure_damage_multiplier": profile.settings.get("structure_damage_multiplier", 1.0),
                    "cluster_id": profile.settings.get("cluster_id", ""),
                    "alt_save_directory_name": profile.settings.get("alt_save_directory_name", profile.name),
                    "is_cluster_node": profile.settings.get("is_cluster_node", False)
                },
                "ini_sections": {
                    "Game.ini": ProfileExporter._read_ini_section(profile, "Game.ini"),
                    "GameUserSettings.ini": ProfileExporter._read_ini_section(profile, "GameUserSettings.ini")
                }
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            return True, f"Профиль экспортирован в:\n{filepath}"
        except Exception as e:
            return False, f"Ошибка экспорта: {str(e)}"
    
    @staticmethod
    def _read_ini_section(profile: ServerProfile, filename: str) -> dict:
        """Прочитать секции из INI файла"""
        try:
            ini_path = Path(profile.server_path) / "ShooterGame" / "Saved" / "Config" / "WindowsServer" / filename
            if not ini_path.exists():
                return {}
            
            content = ini_path.read_text(encoding='utf-8')
            sections = {}
            current_section = None
            
            for line in content.splitlines():
                line = line.strip()
                if line.startswith('[') and line.endswith(']'):
                    current_section = line[1:-1]
                    sections[current_section] = {}
                elif current_section and '=' in line and not line.startswith(';'):
                    key, value = line.split('=', 1)
                    sections[current_section][key.strip()] = value.strip()
            
            return sections
        except:
            return {}
    
    @staticmethod
    def import_profile(filepath: str, target_name: str = None) -> tuple[bool, str, ServerProfile]:
        """Импортировать профиль из JSON файла"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Проверка версии формата
            if data.get("format_version") != ProfileExporter.FORMAT_VERSION:
                return False, f"Несовместимая версия профиля: {data.get('format_version')}", None
            
            # Определяем имя профиля
            profile_name = target_name or data["profile_name"]
            
            # Создаём новый профиль
            from config.profile import ServerProfile
            profile = ServerProfile(profile_name)
            
            # Копируем настройки сервера
            settings = data.get("server_settings", {})
            for key, value in settings.items():
                profile.settings[key] = value
            
            # Обновляем имя если нужно
            profile.settings["name"] = profile_name
            profile.name = profile_name
            
            # Сохраняем профиль
            profile.save()
            
            # Импортируем INI секции (если есть)
            ini_data = data.get("ini_sections", {})
            if ini_data:
                ProfileExporter._write_ini_sections(profile, ini_data)
            
            return True, f"Профиль '{profile_name}' импортирован успешно", profile
        
        except Exception as e:
            return False, f"Ошибка импорта: {str(e)}", None
    
    @staticmethod
    def _write_ini_sections(profile: ServerProfile, ini_data: dict):
        """Записать секции в INI файлы"""
        try:
            from core.ini_editor import IniEditor
            editor = IniEditor(profile.server_path)
            
            for filename, sections in ini_data.items():
                if filename == "GameUserSettings.ini":
                    ini_type = "gus"
                elif filename == "Game.ini":
                    ini_type = "game"
                else:
                    continue
                
                for section, settings in sections.items():
                    for key, value in settings.items():
                        editor.update_setting(ini_type, section, key, value)
        except:
            pass  # Не критично если не удалось импортировать INI
    
    @staticmethod
    def clone_settings(source_profile: ServerProfile, target_profile: ServerProfile) -> tuple[bool, str]:
        """Скопировать настройки с одного сервера на другой (без путей!)"""
        try:
            # Копируем только настройки сервера, НЕ пути
            safe_keys = [
                "name", "rcon_port", "rcon_password", "query_port", "server_port",
                "max_players", "server_password", "admin_password", "difficulty",
                "day_cycle_speed", "player_damage_multiplier", "structure_damage_multiplier",
                "cluster_id", "alt_save_directory_name", "is_cluster_node"
            ]
            
            for key in safe_keys:
                if key in source_profile.settings:
                    target_profile.settings[key] = source_profile.settings[key]
            
            # Сохраняем целевой профиль
            target_profile.save()
            
            # Копируем INI файлы (опционально)
            source_ini_dir = Path(source_profile.server_path) / "ShooterGame" / "Saved" / "Config" / "WindowsServer"
            target_ini_dir = Path(target_profile.server_path) / "ShooterGame" / "Saved" / "Config" / "WindowsServer"
            
            if source_ini_dir.exists():
                target_ini_dir.mkdir(parents=True, exist_ok=True)
                for ini_file in ["Game.ini", "GameUserSettings.ini"]:
                    src = source_ini_dir / ini_file
                    dst = target_ini_dir / ini_file
                    if src.exists():
                        dst.write_text(src.read_text(encoding='utf-8'), encoding='utf-8')
            
            return True, f"Настройки скопированы с '{source_profile.name}' на '{target_profile.name}'"
        except Exception as e:
            return False, f"Ошибка клонирования: {str(e)}"