"""Виджет чата — ваш приоритет №1"""
from tkinter import Frame, Text, Entry, Button, Scrollbar, END, DISABLED, NORMAL, VERTICAL, RIGHT, LEFT, Y, X, BOTH

class ChatWidget(Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self._create_ui()
    
    def _create_ui(self):
        # Поле чата
        self.text = Text(self, bg="#000", fg="#0f0", font=("Consolas", 10), wrap="word", height=20)
        self.text.pack(fill=BOTH, expand=True, side=LEFT, padx=(0, 5))
        self.text.config(state=DISABLED)
        
        # Скроллбар
        scrollbar = Scrollbar(self, orient=VERTICAL, command=self.text.yview)
        scrollbar.pack(side=RIGHT, fill=Y)
        self.text.config(yscrollcommand=scrollbar.set)
        
        # Плейсхолдер
        self.add_message("[SYSTEM] Game_Chat готов к работе")
    
    def add_message(self, message: str):
        self.text.config(state=NORMAL)
        self.text.insert(END, message + "\n")
        self.text.see(END)
        self.text.config(state=DISABLED)
    
    def clear(self):
        self.text.config(state=NORMAL)
        self.text.delete("1.0", END)
        self.text.config(state=DISABLED)