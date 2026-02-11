"""Базовый редактор GameUserSettings.ini"""
from tkinter import Frame, Text, Scrollbar, END
from .base_tab import BaseIniTab

class GUSIniTab(BaseIniTab):
    def __init__(self, parent, profile, **kwargs):
        super().__init__(parent, profile, "GameUserSettings.ini", **kwargs)
        self._create_content()
        self._load_config()
    
    def _create_content(self):
        text_frame = Frame(self)
        text_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        Label = __import__('tkinter', fromlist=['Label']).Label
        Label(text_frame, text="GameUserSettings.ini — сложность, баланс, параметры сервера", 
              font=("Arial", 9, "italic"), fg="#7f8c8d").pack(anchor="w", pady=(0, 5))
        
        self.text = Text(text_frame, bg="#000", fg="#0f0", font=("Consolas", 10), wrap="word", 
                        undo=True, insertbackground="#0f0")
        self.text.pack(side="left", fill="both", expand=True)
        
        scrollbar = Scrollbar(text_frame, orient="vertical", command=self.text.yview)
        scrollbar.pack(side="right", fill="y")
        self.text.config(yscrollcommand=scrollbar.set)
    
    def _do_save(self):
        content = self.text.get("1.0", END).rstrip('\n')
        self.ini_editor.gus_ini.write_text(content, encoding='utf-8')
    
    def _do_load(self):
        if self.ini_editor.gus_ini.exists():
            content = self.ini_editor.gus_ini.read_text(encoding='utf-8')
            self.text.delete("1.0", END)
            self.text.insert(END, content)
        else:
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
DifficultyOffset=1.0
DayCycleSpeedScale=1.0
PlayerDamageMultiplier=1.0
StructureDamageMultiplier=1.0
"""
            self.text.delete("1.0", END)
            self.text.insert(END, default)