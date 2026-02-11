"""Главное окно с вкладками серверов вверху"""
from tkinter import Tk, Frame, Button, Label, StringVar, Toplevel, messagebox, ttk, filedialog
from config.profile_manager import ProfileManager
from ui.server_tab import ServerTab

class MainWindow(Tk):
    def __init__(self):
        super().__init__()
        self.title("ARK ASA Manager — Multi-Server")
        self.geometry("950x700")
        self.profile_manager = ProfileManager()
        self.tabs = {}
        self._create_ui()
    
    def _create_ui(self):
        top_bar = Frame(self, bg="#1a1a1a", height=50)
        top_bar.pack(fill="x", side="top")
        
        btn_frame = Frame(top_bar, bg="#1a1a1a")
        btn_frame.pack(side="left", padx=15)
        
        Button(
            btn_frame,
            text="➕ Добавить",
            command=self._add_server_dialog,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=6
        ).pack(side="left", padx=5)
        
        Button(
            btn_frame,
            text="✂️ Удалить",
            command=self._delete_server,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=6
        ).pack(side="left", padx=5)
        
        Button(
            btn_frame,
            text="🔄 Переименовать",
            command=self._rename_server,
            bg="#f39c12",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=6
        ).pack(side="left", padx=5)
        
        Button(
            btn_frame,
            text="📥 Импорт профиля",
            command=self._global_import,
            bg="#3498db",
            fg="white",
            font=("Arial", 10),
            padx=12,
            pady=6
        ).pack(side="left", padx=5)
        
        Label(
            top_bar,
            text="ARK ASA Manager — Multi-Server",
            bg="#1a1a1a",
            fg="#00ff99",
            font=("Consolas", 16, "bold")
        ).pack(side="left", padx=15)
        
        self.global_status = StringVar(value="Серверов: 0")
        Label(
            top_bar,
            textvariable=self.global_status,
            bg="#1a1a1a",
            fg="#7f8c8d",
            font=("Arial", 10)
        ).pack(side="right", padx=15)
        
        self.tab_control = ttk.Notebook(self)
        self.tab_control.pack(fill="both", expand=True, padx=5, pady=(0, 5))
        
        self._load_server_tabs()
        self._update_global_status()
    
    def _load_server_tabs(self):
        for _ in range(len(self.tabs)):
            try:
                self.tab_control.forget(0)
            except:
                break
        self.tabs.clear()
        
        for name in self.profile_manager.get_profile_names():
            profile = self.profile_manager.get_profile(name)
            tab = ServerTab(self.tab_control, profile, 
                          on_status_change=self._on_server_status_change,
                          profile_manager=self.profile_manager)
            self.tab_control.add(tab, text=name)
            self.tabs[name] = tab
        
        self._update_tab_icons()
    
    def _update_tab_icons(self):
        for idx, name in enumerate(self.profile_manager.get_profile_names()):
            if name in self.tabs:
                status = self.tabs[name].get_status()
                icon = {"running": "🟢", "stopped": "🟠", "not_installed": "🔴"}.get(status, "⚪")
                try:
                    self.tab_control.tab(idx, text=f"{icon} {name}")
                except:
                    pass
    
    def _on_server_status_change(self, server_name, status):
        self._update_tab_icons()
        self._update_global_status()
    
    def _update_global_status(self):
        profiles = self.profile_manager.get_profile_names()
        running = sum(1 for p in profiles if self.tabs.get(p) and self.tabs[p].get_status() == "running")
        self.global_status.set(f"Серверов: {len(profiles)} | Онлайн: {running}")
    
    def _add_server_dialog(self):
        from tkinter import Toplevel, Frame, Label, Entry, StringVar, Button
        
        win = Toplevel(self)
        win.title("Добавить сервер")
        win.geometry("400x200")
        win.transient(self)
        win.grab_set()
        
        frame = Frame(win, padx=20, pady=20)
        frame.pack(fill="both", expand=True)
        
        Label(frame, text="Имя сервера:", font=("Arial", 11)).pack(anchor="w")
        name_var = StringVar(value=f"Server{len(self.profile_manager.get_profile_names()) + 1}")
        Entry(frame, textvariable=name_var, font=("Arial", 11), width=40).pack(fill="x", pady=(5, 15))
        
        btn_frame = Frame(frame)
        btn_frame.pack(fill="x", pady=10)
        
        def create():
            name = name_var.get().strip()
            if not name:
                messagebox.showerror("Ошибка", "Имя сервера не может быть пустым")
                return
            
            try:
                self.profile_manager.create_profile(name)
                win.destroy()
                self._load_server_tabs()
                self._update_global_status()
                messagebox.showinfo("Успех", f"Сервер '{name}' добавлен")
            except ValueError as e:
                messagebox.showerror("Ошибка", str(e))
        
        Button(btn_frame, text="✅ Создать", command=create, bg="#27ae60", fg="white", width=12, font=("Arial", 10, "bold")).pack(side="left", padx=5)
        Button(btn_frame, text="❌ Отмена", command=win.destroy, bg="#e74c3c", fg="white", width=12, font=("Arial", 10, "bold")).pack(side="right", padx=5)
    
    def _delete_server(self):
        current_tab = self.tab_control.select()
        if not current_tab:
            return
        
        tab_name = self.tab_control.tab(current_tab, "text").split(" ")[-1]
        if len(self.profile_manager.get_profile_names()) <= 1:
            messagebox.showerror("Ошибка", "Нельзя удалить последний сервер")
            return
        
        if messagebox.askyesno("Подтверждение", f"Удалить профиль '{tab_name}'?\n(Файлы сервера НЕ будут удалены)"):
            if self.profile_manager.delete_profile(tab_name):
                self._load_server_tabs()
                self._update_global_status()
                messagebox.showinfo("Успех", f"Профиль '{tab_name}' удалён")
            else:
                messagebox.showerror("Ошибка", "Невозможно удалить основной сервер")
    
    def _rename_server(self):
        current_tab = self.tab_control.select()
        if not current_tab:
            return
        
        tab_name = self.tab_control.tab(current_tab, "text").split(" ")[-1]
        
        from tkinter import simpledialog
        new_name = simpledialog.askstring(
            "Переименовать сервер",
            "Введите новое имя для сервера:",
            initialvalue=tab_name
        )
        
        if new_name and new_name.strip():
            if self.profile_manager.rename_profile(tab_name, new_name.strip()):
                self._load_server_tabs()
                self._update_global_status()
                messagebox.showinfo("Успех", f"Сервер '{tab_name}' переименован в '{new_name}'")
            else:
                messagebox.showerror("Ошибка", "Имя сервера уже используется")
    
    def _global_import(self):
        filepath = filedialog.askopenfilename(
            title="Импорт профиля сервера",
            filetypes=[("JSON файлы", "*.json"), ("Все файлы", "*.*")]
        )
        
        if filepath:
            success, msg = self.profile_manager.import_profile(filepath)
            if success:
                messagebox.showinfo("Импорт", msg)
                self._load_server_tabs()
                self._update_global_status()
            else:
                messagebox.showerror("Ошибка импорта", msg)