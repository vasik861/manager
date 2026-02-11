"""Базовый класс для всех вкладок редактора INI"""
from tkinter import Frame, Label, Button, StringVar, messagebox
from tkinter import ttk
from core.ini_editor import IniEditor as CoreIniEditor

class BaseIniTab(Frame):
    def __init__(self, parent, profile, tab_name, **kwargs):
        super().__init__(parent, **kwargs)
        self.profile = profile
        self.ini_editor = CoreIniEditor(profile.server_path)
        self.tab_name = tab_name
        self.status_var = StringVar(value="Готов к работе")
        self._create_ui()
    
    def _create_ui(self):
        # Верхняя панель с кнопками
        top_frame = Frame(self, bg="#f8f9fa", height=60)
        top_frame.pack(fill="x", side="top", pady=5)
        
        # Кнопки управления (общие для всех вкладок)
        btn_frame = Frame(top_frame, bg="#f8f9fa")
        btn_frame.pack(side="left", padx=15)
        
        Button(
            btn_frame,
            text="💾 Сохранить",
            command=self._save_config,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            height=2
        ).pack(side="left", padx=4)
        
        Button(
            btn_frame,
            text="🔄 Обновить",
            command=self._load_config,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            height=2
        ).pack(side="left", padx=4)
        
        # Статус
        Label(
            top_frame,
            textvariable=self.status_var,
            font=("Consolas", 10),
            bg="#f8f9fa",
            fg="#2c3e50"
        ).pack(side="right", padx=25)
    
    def _save_config(self):
        """Сохранить конфигурацию в соответствующий файл"""
        try:
            self._do_save()
            messagebox.showinfo("Успех", f"Конфигурация '{self.tab_name}' сохранена в Game.ini")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить конфигурацию:\n{str(e)}")
    
    def _load_config(self):
        """Загрузить конфигурацию из файла"""
        try:
            self._do_load()
            self.status_var.set(f"{self.tab_name} загружен")
        except Exception as e:
            self.status_var.set(f"Ошибка загрузки: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить конфигурацию:\n{str(e)}")
    
    def _do_save(self):
        """Реализуется в дочерних классах"""
        pass
    
    def _do_load(self):
        """Реализуется в дочерних классах"""
        pass