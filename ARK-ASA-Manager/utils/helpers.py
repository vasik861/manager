"""Вспомогательные функции"""
import os
from pathlib import Path
from tkinter import Toplevel, Label

class Tooltip:
    """Подсказки при наведении на элементы"""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip_window = None
        widget.bind("<Enter>", self.show_tooltip)
        widget.bind("<Leave>", self.hide_tooltip)
    
    def show_tooltip(self, event):
        x, y = self.widget.winfo_pointerxy()
        self.tooltip_window = Toplevel(self.widget)
        self.tooltip_window.wm_overrideredirect(True)
        self.tooltip_window.wm_geometry(f"+{x+10}+{y+10}")
        label = Label(
            self.tooltip_window,
            text=self.text,
            background="#ffffe0",
            relief="solid",
            borderwidth=1,
            padx=5,
            pady=5
        )
        label.pack()
    
    def hide_tooltip(self, event):
        if self.tooltip_window:
            self.tooltip_window.destroy()

def ensure_dir(path: str) -> Path:
    """Создать папку, если не существует"""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p

def is_port_free(port: int) -> bool:
    """Проверить, свободен ли порт"""
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) != 0