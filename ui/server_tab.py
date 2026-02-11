"""Вкладка одного сервера: управление + настройки с адаптивным интерфейсом"""
from tkinter import Frame, Button, Label, StringVar, ttk, messagebox, Toplevel, Text, Scrollbar
from core.server import ServerController
from ui.settings_panel import SettingsPanel
from config.profile_manager import ProfileManager
from ui.ini_tabs.game_ini_tab import GameIniTab
from ui.ini_tabs.gus_ini_tab import GUSIniTab
from ui.ini_tabs.craft_cost_tab import CraftCostTab
from ui.ini_tabs.stack_size_tab import StackSizeTab
from ui.ini_tabs.player_stats_tab import PlayerStatsTab
from ui.ini_tabs.perlevel_stats_tab import PerLevelStatsTab
from ui.ini_tabs.mods_tab import ModsTab
import threading

class ServerTab(Frame):
    def __init__(self, parent, profile, on_status_change=None, profile_manager=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.profile = profile
        self.profile_manager = profile_manager or ProfileManager()
        self.controller = ServerController(profile)
        self.on_status_change = on_status_change
        self._create_ui()
        self._update_status()
        self._update_monitoring()
        self.bind("<Configure>", self._on_resize)
    
    def _create_ui(self):
        # Верхняя панель управления (адаптивная)
        self.top_frame = Frame(self, bg="#f0f2f5", height=60)
        self.top_frame.pack(fill="x", side="top", pady=5)
        
        # Левая часть: кнопки управления
        self.btn_frame = Frame(self.top_frame, bg="#f0f2f5")
        self.btn_frame.pack(side="left", padx=15)
        
        # Кнопки управления с подсказками
        self.start_btn = self._create_button(self.btn_frame, "▶ Старт", self._start, "#2ecc71", "#27ae60", 10, "Запустить сервер (Ctrl+S)")
        self.stop_btn = self._create_button(self.btn_frame, "⏹ Стоп", self._stop, "#e74c3c", "#c0392b", 10, "Остановить сервер (Ctrl+X)")
        self.restart_btn = self._create_button(self.btn_frame, "🔄 Рестарт", self._restart, "#f39c12", "#d35400", 10, "Перезапустить сервер (Ctrl+R)")
        self.chat_btn = self._create_button(self.btn_frame, "💬 Чат", self._open_chat, "#3498db", "#2980b9", 10, "Открыть окно чата (Ctrl+C)")
        self.backup_btn = self._create_button(self.btn_frame, "💾 Бэкап", self._create_backup, "#9b59b6", "#8e44ad", 10, "Создать резервную копию (Ctrl+B)")
        
        # Мониторинг производительности
        self.monitor_frame = Frame(self.top_frame, bg="#f0f2f5")
        self.monitor_frame.pack(side="left", padx=20)
        
        self.cpu_var = StringVar(value="CPU: —")
        self.ram_var = StringVar(value="RAM: —")
        self.uptime_var = StringVar(value="Время работы: —")
        
        self._create_monitor_label(self.monitor_frame, self.cpu_var, "#2ecc71")
        self._create_monitor_label(self.monitor_frame, self.ram_var, "#3498db")
        self._create_monitor_label(self.monitor_frame, self.uptime_var, "#9b59b6")
        
        # Правая часть: инструменты (адаптивная)
        self.tools_frame = Frame(self.top_frame, bg="#f0f2f5")
        self.tools_frame.pack(side="right", padx=15)
        
        # Кнопка синхронизации (вернулась!)
        self.sync_btn = self._create_button(self.tools_frame, "🔄 Синхронизировать", self._sync_dialog, "#f39c12", "#d35400", 15, "Синхронизировать настройки с другим сервером")
        
        self.logs_btn = self._create_button(self.tools_frame, "📄 Логи", self._show_logs, "#7f8c8d", "#95a5a6", 8, "Последние события сервера")
        self.export_btn = self._create_button(self.tools_frame, "📤 Экспорт", self._export_profile, "#9b59b6", "#8e44ad", 10, "Экспортировать настройки")
        self.import_btn = self._create_button(self.tools_frame, "📥 Импорт", self._import_profile, "#3498db", "#2980b9", 10, "Импортировать настройки")
        
        # Статус по центру с индикатором
        self.status_frame = Frame(self.top_frame, bg="#f0f2f5")
        self.status_frame.pack(side="right", padx=25)
        
        self.status_var = StringVar(value="Проверка...")
        self.status_label = Label(
            self.status_frame,
            textvariable=self.status_var,
            font=("Segoe UI", 14, "bold"),
            bg="#f0f2f5",
            fg="#2c3e50",
            padx=10,
            pady=5
        )
        self.status_label.pack(side="left")
        
        # Индикатор активности
        self.activity_indicator = Label(
            self.status_frame,
            text="",
            font=("Segoe UI", 16),
            bg="#f0f2f5",
            fg="#3498db"
        )
        self.activity_indicator.pack(side="left", padx=(5, 0))
        
        # Вкладки внутри вкладки (адаптивные)
        self.inner_tabs = ttk.Notebook(self)
        self.inner_tabs.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Вкладка настроек
        settings_frame = SettingsPanel(self.inner_tabs, self.profile)
        self.inner_tabs.add(settings_frame, text="⚙️ Настройки сервера")
        
        # Вкладка консоли (заглушка)
        console_frame = Frame(self.inner_tabs, bg="#1a1a1a")
        Label(console_frame, text="Консоль сервера (будет реализована позже)", 
              bg="#1a1a1a", fg="#7f8c8d", font=("Consolas", 12)).pack(expand=True)
        self.inner_tabs.add(console_frame, text="🖥️ Консоль")
        
        # Вкладка INI редактора
        ini_notebook = ttk.Notebook(self.inner_tabs)
        self.inner_tabs.add(ini_notebook, text="📝 INI редактор")
        
        # Подвкладки INI
        ini_notebook.add(GameIniTab(ini_notebook, self.profile), text="Game.ini")
        ini_notebook.add(GUSIniTab(ini_notebook, self.profile), text="GameUserSettings.ini")
        ini_notebook.add(CraftCostTab(ini_notebook, self.profile), text="Стоимость крафта")
        ini_notebook.add(StackSizeTab(ini_notebook, self.profile), text="Размер стаков")
        ini_notebook.add(PlayerStatsTab(ini_notebook, self.profile), text="Статистика игрока")
        ini_notebook.add(PerLevelStatsTab(ini_notebook, self.profile), text="PerLevelStats")
        ini_notebook.add(ModsTab(ini_notebook, self.profile), text="Моды")
        
        # Горячие клавиши
        self.bind_all("<Control-s>", lambda e: self._start())
        self.bind_all("<Control-x>", lambda e: self._stop())
        self.bind_all("<Control-r>", lambda e: self._restart())
        self.bind_all("<Control-c>", lambda e: self._open_chat())
        self.bind_all("<Control-b>", lambda e: self._create_backup())
    
    def _on_resize(self, event):
        """Обработчик изменения размера окна для адаптивности"""
        width = self.winfo_width()
        
        # Адаптивное скрытие/показ элементов при узком окне
        if width < 1000:
            # Скрываем менее важные элементы
            if hasattr(self, 'sync_btn') and self.sync_btn.winfo_viewable():
                self.sync_btn.pack_forget()
            if hasattr(self, 'monitor_frame') and self.monitor_frame.winfo_viewable():
                for child in self.monitor_frame.winfo_children():
                    child.pack_forget()
                Label(self.monitor_frame, text="📊", bg="#f0f2f5", font=("Segoe UI", 10)).pack(side="left", padx=5)
        else:
            # Восстанавливаем все элементы
            if hasattr(self, 'sync_btn') and not self.sync_btn.winfo_viewable():
                self.sync_btn.pack(side="left", padx=4)
            if hasattr(self, 'monitor_frame'):
                for child in self.monitor_frame.winfo_children():
                    child.destroy()
                self._create_monitor_label(self.monitor_frame, self.cpu_var, "#2ecc71")
                self._create_monitor_label(self.monitor_frame, self.ram_var, "#3498db")
                self._create_monitor_label(self.monitor_frame, self.uptime_var, "#9b59b6")
    
    def _create_button(self, parent, text, command, bg, hover_bg, width=10, tooltip_text=None):
        """Создать кнопку с подсказкой"""
        button = Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg="white",
            font=("Segoe UI", 9, "bold"),
            bd=0,
            padx=12,
            pady=8,
            width=width,
            relief="flat",
            cursor="hand2"
        )
        button.pack(side="left", padx=4)
        
        # Эффекты наведения
        button.bind("<Enter>", lambda e: button.config(bg=hover_bg))
        button.bind("<Leave>", lambda e: button.config(bg=bg))
        
        # Подсказка при наведении
        if tooltip_text:
            self._add_tooltip(button, tooltip_text)
        
        return button
    
    def _add_tooltip(self, widget, text):
        """Добавить подсказку при наведении"""
        tooltip = None
        
        def show_tooltip(event):
            nonlocal tooltip
            x = widget.winfo_rootx() + 25
            y = widget.winfo_rooty() + 25
            
            tooltip = Toplevel(widget)
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{x}+{y}")
            
            label = Label(tooltip, text=text, justify="left",
                          background="#ffffe0", relief="solid", borderwidth=1,
                          font=("Segoe UI", 9))
            label.pack(ipadx=5, ipady=3)
        
        def hide_tooltip(event):
            nonlocal tooltip
            if tooltip:
                tooltip.destroy()
                tooltip = None
        
        widget.bind("<Enter>", show_tooltip)
        widget.bind("<Leave>", hide_tooltip)
    
    def _create_monitor_label(self, parent, textvar, color):
        """Создать лейбл мониторинга"""
        label = Label(
            parent,
            textvariable=textvar,
            font=("Segoe UI", 9, "bold"),
            bg=color,
            fg="white",
            padx=10,
            pady=5,
            bd=0,
            relief="flat"
        )
        label.pack(side="left", padx=5)
        return label
    
    def _update_status(self):
        status = self.controller.get_status()
        icon = {"running": "🟢", "stopped": "🟠", "not_installed": "🔴"}.get(status, "⚪")
        self.status_var.set(f"{icon} {status.upper()}")
        
        # Обновляем цвет статуса и доступность кнопок
        if status == "running":
            self.status_label.config(fg="#27ae60")
            self.start_btn.config(state="disabled")
            self.stop_btn.config(state="normal")
            self.restart_btn.config(state="normal")
            self.backup_btn.config(state="normal")
            self.chat_btn.config(state="normal")
        elif status == "stopped":
            self.status_label.config(fg="#f39c12")
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self.restart_btn.config(state="disabled")
            self.backup_btn.config(state="normal")
            self.chat_btn.config(state="disabled")
        else:
            self.status_label.config(fg="#e74c3c")
            self.start_btn.config(state="disabled")
            self.stop_btn.config(state="disabled")
            self.restart_btn.config(state="disabled")
            self.backup_btn.config(state="disabled")
            self.chat_btn.config(state="disabled")
        
        self.after(2000, self._update_status)
    
    def _update_monitoring(self):
        """Обновить данные мониторинга каждые 5 секунд"""
        if self.controller.running:
            data = self.controller.get_monitoring_data()
            self.cpu_var.set(f"CPU: {data['cpu']}%")
            self.ram_var.set(f"RAM: {int(data['ram'])} MB")
            self.uptime_var.set(f"Работает: {data['uptime']}")
        else:
            self.cpu_var.set("CPU: —")
            self.ram_var.set("RAM: —")
            self.uptime_var.set("Время работы: —")
        
        self.after(5000, self._update_monitoring)
    
    def _show_activity(self, message):
        """Показать индикатор активности"""
        self.activity_indicator.config(text="●")
        self.status_var.set(message)
        
        def hide():
            self.activity_indicator.config(text="")
        
        self.after(2000, hide)
    
    def _start(self):
        if self.controller.running:
            messagebox.showinfo("Информация", "Сервер уже запущен")
            return
        
        # Показываем прогресс
        progress_win = self._show_progress("Запуск сервера", "Инициализация...")
        
        def do_start():
            success, msg = self.controller.start()
            progress_win.destroy()
            
            if success:
                self._show_success("Сервер запущен", msg)
            else:
                self._show_error("Ошибка запуска", msg)
        
        threading.Thread(target=do_start, daemon=True).start()
    
    def _stop(self):
        if not self.controller.running:
            messagebox.showinfo("Информация", "Сервер уже остановлен")
            return
        
        # Проверяем наличие игроков (заглушка)
        player_count = 0  # В реальной реализации: получить через RCON
        
        if player_count > 0:
            if not messagebox.askyesno(
                "Подтверждение остановки", 
                f"На сервере находятся {player_count} игрок(ов).\nОстановить сервер?"
            ):
                return
        
        progress_win = self._show_progress("Остановка сервера", "Сохранение мира...")
        
        def do_stop():
            success, msg = self.controller.stop()
            progress_win.destroy()
            
            if success:
                self._show_success("Сервер остановлен", msg)
            else:
                self._show_error("Ошибка остановки", msg)
        
        threading.Thread(target=do_stop, daemon=True).start()
    
    def _restart(self):
        if not self.controller.running:
            messagebox.showinfo("Информация", "Сервер не запущен. Сначала запустите сервер.")
            return
        
        if not messagebox.askyesno("Подтверждение", "Перезапустить сервер?\nВсе игроки будут отключены."):
            return
        
        progress_win = self._show_progress("Перезапуск сервера", "Остановка...")
        
        def do_restart():
            # Сначала останавливаем
            success, msg = self.controller.stop()
            if success:
                progress_win.title("Перезапуск сервера")
                # Обновляем прогресс
                for child in progress_win.winfo_children():
                    if isinstance(child, Label):
                        child.config(text="Ожидание 5 секунд...")
                progress_win.update()
                
                import time
                time.sleep(5)
                
                # Запускаем заново
                success, msg = self.controller.start()
            
            progress_win.destroy()
            
            if success:
                self._show_success("Сервер перезапущен", msg)
            else:
                self._show_error("Ошибка перезапуска", msg)
        
        threading.Thread(target=do_restart, daemon=True).start()
    
    def _open_chat(self):
        """Открыть окно чата"""
        if not self.controller.running:
            messagebox.showwarning("Ошибка", "Сервер не запущен. Сначала запустите сервер.")
            return
        
        from ui.chat_window import ChatWindow
        ChatWindow(self, self.profile)
    
    def _create_backup(self):
        """Создать бэкап сервера"""
        if not messagebox.askyesno("Подтверждение", "Создать резервную копию сервера?"):
            return
        
        progress_win = self._show_progress("Создание бэкапа", "Архивация файлов...")
        
        def do_backup():
            success, msg = self.controller.create_backup()
            progress_win.destroy()
            
            if success:
                self._show_success("Бэкап создан", msg)
            else:
                self._show_error("Ошибка бэкапа", msg)
        
        threading.Thread(target=do_backup, daemon=True).start()
    
    def _show_progress(self, title, message):
        """Показать окно прогресса"""
        win = Toplevel(self)
        win.title(title)
        win.geometry("300x100")
        win.transient(self)
        win.grab_set()
        win.resizable(False, False)
        
        frame = Frame(win, padx=20, pady=20)
        frame.pack(fill="both", expand=True)
        
        label = Label(frame, text=message, font=("Segoe UI", 10))
        label.pack(pady=5)
        label.name = "label"  # Для поиска при обновлении
        
        # Простой индикатор активности
        indicator = Label(frame, text="● ● ●", font=("Segoe UI", 16), fg="#3498db")
        indicator.pack(pady=5)
        
        # Анимация точек
        def animate():
            text = indicator.cget("text")
            if text == "● ● ●":
                indicator.config(text="○ ● ●")
            elif text == "○ ● ●":
                indicator.config(text="○ ○ ●")
            elif text == "○ ○ ●":
                indicator.config(text="○ ○ ○")
            else:
                indicator.config(text="● ● ●")
            if win.winfo_exists():
                win.after(300, animate)
        
        animate()
        
        win.update_idletasks()
        x = self.winfo_rootx() + self.winfo_width()//2 - win.winfo_width()//2
        y = self.winfo_rooty() + self.winfo_height()//2 - win.winfo_height()//2
        win.geometry(f"+{x}+{y}")
        
        return win
    
    def _show_success(self, title, message):
        """Показать уведомление об успехе"""
        messagebox.showinfo(title, message)
        self._show_activity(f"✓ {title}")
    
    def _show_error(self, title, message):
        """Показать уведомление об ошибке"""
        messagebox.showerror(title, message)
        self._show_activity(f"✗ {title}")
    
    def _show_logs(self):
        """Показать последние логи сервера"""
        log_window = Toplevel(self)
        log_window.title(f"Логи — {self.profile.name}")
        log_window.geometry("850x500")
        
        # Заголовок
        header_frame = Frame(log_window, bg="#2c3e50", height=40)
        header_frame.pack(fill="x")
        Label(header_frame, text=f"Последние события сервера '{self.profile.name}'", 
              font=("Segoe UI", 12, "bold"), bg="#2c3e50", fg="white", pady=10).pack()
        
        # Текстовое поле с логами
        text_frame = Frame(log_window)
        text_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        log_text = Text(text_frame, bg="#1a1a1a", fg="#0f0", font=("Consolas", 10), wrap="none")
        log_text.pack(side="left", fill="both", expand=True)
        
        scrollbar = Scrollbar(text_frame, orient="vertical", command=log_text.yview)
        scrollbar.pack(side="right", fill="y")
        log_text.config(yscrollcommand=scrollbar.set)
        
        # Загружаем логи
        logs = self.controller.logger.get_recent_logs(200)
        for line in logs:
            # Цветовая подсветка по типу сообщения
            if "ERROR" in line or "CRITICAL" in line:
                log_text.insert("end", line, "error")
                log_text.tag_config("error", foreground="#ff5555")
            elif "WARNING" in line:
                log_text.insert("end", line, "warning")
                log_text.tag_config("warning", foreground="#ffaa00")
            elif "INFO" in line:
                log_text.insert("end", line, "info")
                log_text.tag_config("info", foreground="#55ff55")
            else:
                log_text.insert("end", line)
        
        log_text.config(state="disabled")
        log_text.see("end")
        
        # Кнопки внизу
        btn_frame = Frame(log_window, bg="#f0f2f5", height=50)
        btn_frame.pack(fill="x", side="bottom")
        
        Button(btn_frame, text="Обновить", command=lambda: self._reload_logs(log_text),
               bg="#3498db", fg="white", font=("Segoe UI", 10, "bold"), width=12).pack(side="left", padx=10, pady=10)
        Button(btn_frame, text="Очистить экран", command=lambda: log_text.delete("1.0", "end"),
               bg="#95a5a6", fg="white", font=("Segoe UI", 10, "bold"), width=15).pack(side="left", padx=5, pady=10)
        Button(btn_frame, text="Закрыть", command=log_window.destroy,
               bg="#e74c3c", fg="white", font=("Segoe UI", 10, "bold"), width=12).pack(side="right", padx=10, pady=10)
    
    def _reload_logs(self, text_widget):
        """Обновить логи в окне"""
        text_widget.config(state="normal")
        text_widget.delete("1.0", "end")
        
        logs = self.controller.logger.get_recent_logs(200)
        for line in logs:
            if "ERROR" in line or "CRITICAL" in line:
                text_widget.insert("end", line, "error")
                text_widget.tag_config("error", foreground="#ff5555")
            elif "WARNING" in line:
                text_widget.insert("end", line, "warning")
                text_widget.tag_config("warning", foreground="#ffaa00")
            elif "INFO" in line:
                text_widget.insert("end", line, "info")
                text_widget.tag_config("info", foreground="#55ff55")
            else:
                text_widget.insert("end", line)
        
        text_widget.config(state="disabled")
        text_widget.see("end")
    
    def _sync_dialog(self):
        """Открыть окно синхронизации с выбором серверов"""
        from ui.sync_dialog import SyncDialog
        SyncDialog(self, self.profile, self.profile_manager)
    
    def _export_profile(self):
        """Экспортировать профиль"""
        filepath = self._get_save_path("Экспорт профиля", f"{self.profile.name}_profile.json")
        if filepath:
            success, msg = self.profile_manager.export_profile(self.profile.name, filepath)
            if success:
                self._show_success("Экспорт", msg)
            else:
                self._show_error("Ошибка", msg)
    
    def _import_profile(self):
        """Импортировать профиль"""
        filepath = self._get_open_path("Импорт профиля")
        if filepath:
            new_name = self._get_name_input("Импорт профиля", "Введите имя для нового профиля:", f"{self.profile.name}_imported")
            if new_name:
                success, msg = self.profile_manager.import_profile(filepath, new_name)
                if success:
                    self._show_success("Импорт", msg)
                    # Перезагружаем вкладки
                    if hasattr(self.master.master, '_load_server_tabs'):
                        self.master.master._load_server_tabs()
                else:
                    self._show_error("Ошибка", msg)
    
    def _get_save_path(self, title, default_name):
        """Получить путь для сохранения"""
        from tkinter import filedialog
        return filedialog.asksaveasfilename(
            title=title,
            defaultextension=".json",
            filetypes=[("JSON файлы", "*.json"), ("Все файлы", "*.*")],
            initialfile=default_name
        )
    
    def _get_open_path(self, title):
        """Получить путь для открытия"""
        from tkinter import filedialog
        return filedialog.askopenfilename(
            title=title,
            filetypes=[("JSON файлы", "*.json"), ("Все файлы", "*.*")]
        )
    
    def _get_name_input(self, title, prompt, default):
        """Получить имя через диалог"""
        from tkinter import simpledialog
        return simpledialog.askstring(title, prompt, initialvalue=default)
    
    def get_status(self) -> str:
        return self.controller.get_status()