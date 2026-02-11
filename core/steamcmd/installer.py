"""Установка и обновление сервера через SteamCMD"""
import os
import subprocess
import tempfile
from pathlib import Path
from utils.helpers import ensure_dir
from config.global_config import GlobalConfig

class SteamCmdInstaller:
    def __init__(self, install_path: str):
        self.install_path = Path(install_path)
        self.global_config = GlobalConfig()
        self.steamcmd_dir = ensure_dir(Path(self.global_config.steamcmd_path))
        self.steamcmd_exe = self.steamcmd_dir / "steamcmd.exe"
    
    def is_steamcmd_installed(self) -> bool:
        """Проверить наличие SteamCMD"""
        return self.steamcmd_exe.exists()
    
    def install_steamcmd(self) -> tuple[bool, str]:
        """Скачать и установить SteamCMD"""
        if self.is_steamcmd_installed():
            return True, "SteamCMD уже установлен"
        
        try:
            # Скачиваем установщик
            import requests
            url = "https://steamcdn-a.akamaihd.net/client/installer/steamcmd.zip"
            zip_path = Path(tempfile.gettempdir()) / "steamcmd.zip"
            
            with requests.get(url, stream=True) as r:
                r.raise_for_status()
                with open(zip_path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
            
            # Распаковываем
            import zipfile
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.steamcmd_dir)
            
            zip_path.unlink()
            return self.is_steamcmd_installed(), "SteamCMD установлен успешно" if self.is_steamcmd_installed() else "Ошибка установки SteamCMD"
        except Exception as e:
            return False, f"Ошибка установки SteamCMD: {str(e)}"
    
    def install_server(self, validate: bool = False) -> tuple[bool, str]:
        """Установить/обновить сервер ARK ASA"""
        if not self.is_steamcmd_installed():
            success, msg = self.install_steamcmd()
            if not success:
                return False, msg
        
        # Создаём скрипт SteamCMD
        script_content = f"""
@ShutdownOnFailedCommand 1
@NoPromptForPassword 1
force_install_dir "{self.install_path}"
login anonymous
app_update 2251250 {"validate" if validate else ""}
quit
"""
        script_path = Path(tempfile.gettempdir()) / "ark_ase_install.txt"
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script_content)
        
        # Запускаем SteamCMD
        try:
            result = subprocess.run(
                [str(self.steamcmd_exe), f"+runscript {script_path}"],
                capture_output=True,
                text=True,
                timeout=3600  # 1 час максимум
            )
            
            # Проверяем успешность
            if "Success! App '2251250' fully installed" in result.stdout or "Update completed" in result.stdout:
                return True, "Сервер установлен успешно"
            else:
                return False, f"Ошибка установки:\n{result.stdout[-500:]}"
        except subprocess.TimeoutExpired:
            return False, "Таймаут установки (более 1 часа)"
        except Exception as e:
            return False, f"Ошибка установки: {str(e)}"