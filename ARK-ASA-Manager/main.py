#!/usr/bin/env python3
"""Точка входа"""
import sys
import tkinter as tk

def check_dependencies():
    missing = []
    for pkg in ["psutil", "requests"]:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    
    if missing:
        root = tk.Tk()
        root.withdraw()
        import tkinter.messagebox as mb
        mb.showerror(
            "Зависимости отсутствуют",
            "Установите зависимости:\n\npip install " + " ".join(missing)
        )
        sys.exit(1)

if __name__ == "__main__":
    check_dependencies()
    from ui.main_window import MainWindow
    app = MainWindow()
    app.mainloop()