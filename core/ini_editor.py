"""Редактор Game.ini и GameUserSettings.ini"""
from pathlib import Path
import re

class IniEditor:
    def __init__(self, server_path: str):
        self.server_path = Path(server_path)
        self.saved_dir = self.server_path / "ShooterGame" / "Saved" / "Config" / "WindowsServer"
        self.saved_dir.mkdir(parents=True, exist_ok=True)
        self.game_ini = self.saved_dir / "Game.ini"
        self.gus_ini = self.saved_dir / "GameUserSettings.ini"
    
    def ensure_default_configs(self):
        """Создать базовые конфиги если не существуют"""
        if not self.game_ini.exists():
            self.game_ini.write_text("[ServerSettings]\nActiveEvent=0\n", encoding='utf-8')
        
        if not self.gus_ini.exists():
            default = """[/Script/ShooterGame.ShooterGameUserSettings]
MasterAudioVolume=1.000000
MusicAudioVolume=1.000000
SFXAudioVolume=1.000000
VoiceAudioVolume=1.000000
UIScaling=1.000000
bRawMouseValues=False

[/Script/Engine.GameUserSettings]
bUseVSync=False
ResolutionSizeX=1280
ResolutionSizeY=720
LastUserConfirmedResolutionSizeX=1280
LastUserConfirmedResolutionSizeY=720
WindowPosX=-1
WindowPosY=-1
bUseDesktopResolutionForFullscreen=False
FullscreenMode=2
LastConfirmedFullscreenMode=2
Version=5

[ServerSettings]
ServerPassword=
ServerAdminPassword=
RCONEnabled=True
RCONPort=27020
"""
            self.gus_ini.write_text(default, encoding='utf-8')
    
    def update_setting(self, ini_type: str, section: str, key: str, value: str):
        """Обновить настройку в INI файле"""
        ini_file = self.game_ini if ini_type == "game" else self.gus_ini
        
        if not ini_file.exists():
            self.ensure_default_configs()
        
        content = ini_file.read_text(encoding='utf-8')
        
        # Ищем секцию
        section_pattern = re.compile(rf'^\[{re.escape(section)}\]\s*$', re.MULTILINE)
        section_match = section_pattern.search(content)
        
        if section_match:
            # Секция существует — ищем ключ
            key_pattern = re.compile(rf'^{re.escape(key)}\s*=.*$', re.MULTILINE)
            key_match = key_pattern.search(content, section_match.end())
            
            if key_match:
                # Ключ существует — заменяем
                new_line = f"{key}={value}"
                content = content[:key_match.start()] + new_line + content[key_match.end():]
            else:
                # Ключ не существует — добавляем в конец секции
                next_section = re.compile(r'^\[.*\]\s*$', re.MULTILINE)
                next_match = next_section.search(content, section_match.end())
                insert_pos = next_match.start() if next_match else len(content)
                
                indent = '\n' if not content.endswith('\n') else ''
                content = content[:insert_pos] + f"{indent}{key}={value}\n" + content[insert_pos:]
        else:
            # Секция не существует — создаём в конце файла
            content = content.rstrip() + f"\n\n[{section}]\n{key}={value}\n"
        
        ini_file.write_text(content, encoding='utf-8')
    
    def get_setting(self, ini_type: str, section: str, key: str) -> str:
        """Получить значение настройки"""
        ini_file = self.game_ini if ini_type == "game" else self.gus_ini
        
        if not ini_file.exists():
            return ""
        
        content = ini_file.read_text(encoding='utf-8')
        pattern = re.compile(rf'^\[{re.escape(section)}\]\s*$(.*?)^(?:\[|$)', re.MULTILINE | re.DOTALL)
        section_match = pattern.search(content)
        
        if section_match:
            section_content = section_match.group(1)
            key_pattern = re.compile(rf'^{re.escape(key)}\s*=\s*(.*)$', re.MULTILINE)
            key_match = key_pattern.search(section_content)
            if key_match:
                return key_match.group(1).strip()
        
        return ""