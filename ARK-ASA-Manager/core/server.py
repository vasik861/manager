"""Управление сервером ARK ASA с автовосстановлением"""
import subprocess
import time
import psutil
import os
from pathlib import Path
from datetime import datetime, timedelta
from core.logger import ServerLogger

class ServerController:
    def __init__(self, profile):
        self.profile = profile
        self.process = None
        self.running = False
        self.last_heartbeat = 0
        self.restart_count = 0
        self.last_restart_time = 0
        self.max_restarts_per_hour = 5
        self.logger = ServerLogger(profile.name)
        self.cpu_history = []
        self.ram_history = []
        self._start_monitoring()
    
    def _start_monitoring(self):
        """Запустить фоновый мониторинг"""
        import threading
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        self.logger.info("Мониторинг сервера запущен")
    
    def _monitor_loop(self):
        """Цикл мониторинга в фоновом режиме"""
        while self.monitoring_active:
            try:
                current_time = time.time()
                
                # Проверяем хартбит каждые 30 секунд
                if self.running and current_time - self.last_heartbeat > 30:
                    # Проверяем, отвечает ли процесс
                    if self.process and self.process.poll() is None:
                        try:
                            # Простая проверка через psutil
                            proc = psutil.Process(self.process.pid)
                            cpu = proc.cpu_percent(interval=0.5)
                            if cpu < 0.1:  # Процесс "завис"
                                self.logger.warning("Обнаружено зависание сервера. Перезапуск...")
                                self._auto_restart("сервер не отвечает")
                        except:
                            pass
                
                # Ограничиваем частоту проверок
                time.sleep(10)
            except Exception as e:
                self.logger.error(f"Ошибка в цикле мониторинга: {str(e)}")
                time.sleep(30)
    
    def get_status(self) -> str:
        if not self.profile.is_installed:
            return "not_installed"
        
        # Проверяем реальный процесс
        exe_path = self.profile.exe_path
        found = False
        for proc in psutil.process_iter(['exe']):
            try:
                if proc.info['exe'] and Path(proc.info['exe']) == exe_path:
                    self.process = proc
                    self.running = True
                    found = True
                    self.last_heartbeat = time.time()
                    break
            except:
                pass
        
        if not found:
            self.running = False
            self.process = None
        
        return "running" if self.running else "stopped"
    
    def _auto_restart(self, reason: str):
        """Автоматический перезапуск сервера"""
        # Проверка лимита перезапусков
        current_time = time.time()
        if current_time - self.last_restart_time > 3600:
            self.restart_count = 0
        
        if self.restart_count >= self.max_restarts_per_hour:
            self.logger.critical(f"Достигнут лимит перезапусков ({self.max_restarts_per_hour}/час). Автовосстановление отключено.")
            return
        
        self.restart_count += 1
        self.last_restart_time = current_time
        
        # Останавливаем текущий процесс
        try:
            if self.process:
                self.process.terminate()
                try:
                    self.process.wait(timeout=15)
                except:
                    self.process.kill()
        except:
            pass
        
        self.running = False
        self.logger.warning(f"Автоматический перезапуск: {reason} (попытка {self.restart_count}/{self.max_restarts_per_hour})")
        
        # Ждём 10 секунд перед перезапуском
        time.sleep(10)
        
        # Запускаем сервер
        success, msg = self.start()
        if success:
            self.logger.info(f"Сервер успешно перезапущен после: {reason}")
        else:
            self.logger.error(f"Не удалось перезапустить сервер: {msg}")
    
    def start(self) -> tuple[bool, str]:
        if not self.profile.is_installed:
            error_msg = "Сервер не установлен. Укажите путь к папке сервера в настройках профиля."
            self.logger.error(error_msg)
            return False, error_msg
        
        # Базовые параметры
        cmd = [
            str(self.profile.exe_path),
            f"?SessionName={self.profile.settings['name']}",
            f"?ServerPassword={self.profile.settings.get('server_password', '')}",
            f"?AdminPassword={self.profile.settings.get('rcon_password', 'adminpassword')}",
            f"?RCONPort={self.profile.settings.get('rcon_port', 27020)}",
            f"?Port={self.profile.settings.get('query_port', 27015)}",
            f"?MaxPlayers={self.profile.settings.get('max_players', 70)}",
        ]
        
        # Добавляем параметры запуска
        launch_params = self.profile.settings.get("launch_params", "")
        if launch_params:
            cmd.extend(launch_params.split())
        
        # Добавляем обязательные флаги
        if "-server" not in launch_params:
            cmd.append("-server")
        if "-log" not in launch_params:
            cmd.append("-log")
        
        try:
            self.process = subprocess.Popen(
                cmd,
                cwd=str(self.profile.exe_path.parent),
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            self.running = True
            self.last_heartbeat = time.time()
            self.restart_count = 0  # Сбрасываем счётчик после успешного запуска
            success_msg = f"Сервер '{self.profile.name}' запущен (PID: {self.process.pid})"
            self.logger.info(success_msg)
            return True, success_msg
        except Exception as e:
            error_msg = f"Ошибка запуска: {str(e)}"
            self.logger.error(error_msg)
            return False, error_msg
    
    def stop(self) -> tuple[bool, str]:
        if not self.running and self.get_status() != "running":
            warning_msg = "Сервер не запущен"
            self.logger.warning(warning_msg)
            return False, warning_msg
        
        try:
            if self.process:
                self.process.terminate()
                try:
                    self.process.wait(timeout=15)
                except:
                    self.process.kill()
            self.running = False
            success_msg = "Сервер остановлен корректно"
            self.logger.info(success_msg)
            return True, success_msg
        except Exception as e:
            error_msg = f"Ошибка остановки: {str(e)}"
            self.logger.error(error_msg)
            return False, error_msg
    
    def get_monitoring_data(self):
        """Получить данные мониторинга"""
        if not self.running or not self.process:
            return {"cpu": 0, "ram": 0, "uptime": "00:00:00"}
        
        try:
            # CPU %
            cpu_percent = self.process.cpu_percent(interval=0.1)
            self.cpu_history.append(cpu_percent)
            if len(self.cpu_history) > 30:
                self.cpu_history.pop(0)
            
            # RAM MB
            mem_info = self.process.memory_info()
            ram_mb = mem_info.rss / (1024 * 1024)
            self.ram_history.append(ram_mb)
            if len(self.ram_history) > 30:
                self.ram_history.pop(0)
            
            # Время работы
            uptime_seconds = int(time.time() - self.last_heartbeat)
            hours = uptime_seconds // 3600
            minutes = (uptime_seconds % 3600) // 60
            seconds = uptime_seconds % 60
            uptime_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            
            return {
                "cpu": round(cpu_percent, 1),
                "ram": round(ram_mb, 1),
                "uptime": uptime_str,
                "cpu_history": self.cpu_history[-5:],
                "ram_history": self.ram_history[-5:]
            }
        except:
            return {"cpu": 0, "ram": 0, "uptime": "00:00:00"}
    
    def create_backup(self) -> tuple[bool, str]:
        """Создать бэкап сервера"""
        try:
            saved_path = Path(self.profile.server_path) / "ShooterGame" / "Saved"
            if not saved_path.exists():
                error_msg = "Папка Saved не найдена"
                self.logger.error(error_msg)
                return False, error_msg
            
            backup_dir = Path(self.profile.server_path) / "Backups"
            backup_dir.mkdir(exist_ok=True)
            
            backup_name = datetime.now().strftime("%Y%m%d-%H%M%S")
            backup_file = backup_dir / f"{backup_name}.zip"
            
            import zipfile
            with zipfile.ZipFile(backup_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(saved_path):
                    for file in files:
                        if file.endswith(('.log', '.tmp')):
                            continue
                        file_path = Path(root) / file
                        arcname = file_path.relative_to(saved_path.parent)
                        zipf.write(file_path, arcname)
            
            # Очистка старых бэкапов (оставляем последние 7)
            backups = sorted(backup_dir.glob("*.zip"), key=lambda x: x.stat().st_mtime)
            for old_backup in backups[:-7]:
                try:
                    old_backup.unlink()
                except:
                    pass
            
            success_msg = f"Бэкап создан: {backup_file.name}"
            self.logger.info(success_msg)
            return True, success_msg
        except Exception as e:
            error_msg = f"Ошибка бэкапа: {str(e)}"
            self.logger.error(error_msg)
            return False, error_msg
    
    def stop_monitoring(self):
        """Остановить мониторинг при закрытии приложения"""
        self.monitoring_active = False
        if hasattr(self, 'monitor_thread'):
            self.monitor_thread.join(timeout=2)
        self.logger.info("Мониторинг сервера остановлен")