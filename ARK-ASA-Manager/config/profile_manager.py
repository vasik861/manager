"""Менеджер списка серверов с управлением профилями"""
from pathlib import Path
from config.profile import ServerProfile
from config.profile_export import ProfileExporter
from utils.helpers import ensure_dir

class ProfileManager:
    def __init__(self):
        self.config_dir = ensure_dir(Path.home() / "ARK-ASA-Manager")
        self.profiles_dir = ensure_dir(self.config_dir / "profiles")
        self.profiles = {}
        self._load_profiles()
    
    def _load_profiles(self):
        """Загрузить все профили из папки profiles/"""
        for file in self.profiles_dir.glob("*.json"):
            try:
                name = file.stem
                profile = ServerProfile(name)
                self.profiles[name] = profile
            except:
                continue
        
        # Если нет профилей — создаём дефолтный
        if not self.profiles:
            default = ServerProfile("Server1")
            default.save()
            self.profiles["Server1"] = default
    
    def create_profile(self, name: str) -> ServerProfile:
        """Создать новый профиль"""
        if name in self.profiles:
            raise ValueError(f"Профиль '{name}' уже существует")
        
        profile = ServerProfile(name)
        profile.save()
        self.profiles[name] = profile
        return profile
    
    def delete_profile(self, name: str) -> bool:
        """Удалить профиль (без удаления файлов сервера)"""
        if name not in self.profiles or len(self.profiles) <= 1:
            return False
        
        profile = self.profiles[name]
        if profile.profile_path.exists():
            profile.profile_path.unlink()
        
        del self.profiles[name]
        return True
    
    def rename_profile(self, old_name: str, new_name: str) -> bool:
        """Переименовать профиль"""
        if old_name not in self.profiles or new_name in self.profiles:
            return False
        
        profile = self.profiles[old_name]
        profile.settings["name"] = new_name
        profile.name = new_name
        profile.save()
        
        # Удаляем старый файл
        old_path = self.profiles_dir / f"{old_name}.json"
        if old_path.exists():
            old_path.unlink()
        
        # Обновляем словарь
        del self.profiles[old_name]
        self.profiles[new_name] = profile
        return True
    
    def reorder_profiles(self, new_order: list[str]) -> bool:
        """Изменить порядок серверов"""
        # Проверяем, что все имена в новом порядке существуют
        if not all(name in self.profiles for name in new_order):
            return False
        
        # Перестраиваем словарь
        self.profiles = {name: self.profiles[name] for name in new_order}
        return True
    
    def get_profile(self, name: str) -> ServerProfile:
        """Получить профиль по имени"""
        return self.profiles.get(name)
    
    def get_profile_names(self) -> list[str]:
        """Список имён всех профилей"""
        return list(self.profiles.keys())
    
    def get_profiles_ordered(self) -> list[ServerProfile]:
        """Список профилей в порядке отображения"""
        return [self.profiles[name] for name in self.get_profile_names()]
    
    # === НОВЫЕ МЕТОДЫ ДЛЯ ИМПОРТА/ЭКСПОРТА ===
    def export_profile(self, name: str, filepath: str) -> tuple[bool, str]:
        """Экспортировать профиль в файл"""
        profile = self.get_profile(name)
        if not profile:
            return False, f"Профиль '{name}' не найден"
        
        return ProfileExporter.export_profile(profile, filepath)
    
    def import_profile(self, filepath: str, target_name: str = None) -> tuple[bool, str]:
        """Импортировать профиль из файла"""
        success, msg, profile = ProfileExporter.import_profile(filepath, target_name)
        if success and profile:
            self.profiles[profile.name] = profile
        return success, msg
    
    def clone_settings(self, source_name: str, target_name: str) -> tuple[bool, str]:
        """Скопировать настройки между серверами"""
        source = self.get_profile(source_name)
        target = self.get_profile(target_name)
        
        if not source:
            return False, f"Исходный профиль '{source_name}' не найден"
        if not target:
            return False, f"Целевой профиль '{target_name}' не найден"
        
        return ProfileExporter.clone_settings(source, target)