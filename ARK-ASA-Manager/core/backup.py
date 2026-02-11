"""Система автоматических бэкапов"""
import os
import shutil
import zipfile
from pathlib import Path
from datetime import datetime, timedelta
import json

class BackupSystem:
    def __init__(self, server_path: str):
        self.server_path = Path(server_path)
        self.backup_dir = self.server_path / "Backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.schedule_file = self.backup_dir / "schedule.json"
        self._load_schedule()
    
    def _load_schedule(self):
        """Загрузить расписание бэкапов"""
        if self.schedule_file.exists():
            try:
                with open(self.schedule_file, 'r', encoding='utf-8') as f:
                    self.schedule = json.load(f)
            except:
                self.schedule = {"interval_hours": 6, "max_backups": 7, "last_backup": None}
        else:
            self.schedule = {"interval_hours": 6, "max_backups": 7, "last_backup": None}
            self._save_schedule()
    
    def _save_schedule(self):
        """Сохранить расписание бэкапов"""
        with open(self.schedule_file, 'w', encoding='utf-8') as f:
            json.dump(self.schedule, f, indent=2)
    
    def should_create_backup(self) -> bool:
        """Проверить, нужно ли создавать бэкап по расписанию"""
        if not self.schedule["last_backup"]:
            return True
        
        last_backup = datetime.fromisoformat(self.schedule["last_backup"])
        interval = timedelta(hours=self.schedule["interval_hours"])
        return datetime.now() - last_backup >= interval
    
    def create(self, name: str = None) -> tuple[bool, str]:
        """Создать бэкап"""
        saved_path = self.server_path / "ShooterGame" / "Saved"
        if not saved_path.exists():
            return False, "Папка Saved не найдена"
        
        if not name:
            name = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_file = self.backup_dir / f"{name}.zip"
        
        try:
            with zipfile.ZipFile(backup_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(saved_path):
                    for file in files:
                        if file.endswith(('.log', '.tmp')):
                            continue
                        file_path = Path(root) / file
                        arcname = file_path.relative_to(saved_path.parent)
                        zipf.write(file_path, arcname)
            
            # Очистка старых бэкапов
            self._cleanup_old_backups()
            
            # Обновление расписания
            self.schedule["last_backup"] = datetime.now().isoformat()
            self._save_schedule()
            
            return True, f"Бэкап создан: {backup_file.name}"
        except Exception as e:
            return False, f"Ошибка бэкапа: {str(e)}"
    
    def _cleanup_old_backups(self):
        """Очистить старые бэкапы"""
        backups = sorted(self.backup_dir.glob("*.zip"), key=lambda x: x.stat().st_mtime)
        max_backups = self.schedule["max_backups"]
        
        if len(backups) > max_backups:
            for backup in backups[:-max_backups]:
                try:
                    backup.unlink()
                except:
                    pass
    
    def restore(self, backup_name: str) -> tuple[bool, str]:
        """Восстановить бэкап"""
        backup_file = self.backup_dir / backup_name
        if not backup_file.exists():
            return False, f"Бэкап {backup_name} не найден"
        
        saved_path = self.server_path / "ShooterGame" / "Saved"
        
        try:
            # Создаём резервную копию текущих данных
            backup_before_restore = self.backup_dir / f"restore_{datetime.now().strftime('%Y%m%d-%H%M%S')}.zip"
            self.create(name=f"restore_{datetime.now().strftime('%Y%m%d-%H%M%S')}")
            
            # Распаковываем бэкап
            with zipfile.ZipFile(backup_file, 'r') as zipf:
                zipf.extractall(saved_path.parent)
            
            return True, f"Бэкап {backup_name} восстановлен успешно"
        except Exception as e:
            return False, f"Ошибка восстановления: {str(e)}"
    
    def list_backups(self) -> list[dict]:
        """Список доступных бэкапов"""
        backups = []
        for bf in sorted(self.backup_dir.glob("*.zip"), key=lambda x: x.stat().st_mtime, reverse=True):
            backups.append({
                "name": bf.name,
                "size_mb": round(bf.stat().st_size / (1024 * 1024), 2),
                "date": datetime.fromtimestamp(bf.stat().st_mtime).strftime("%d.%m.%Y %H:%M")
            })
        return backups