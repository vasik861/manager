"""Панель настроек сервера с улучшенным CPU Affinity и расположением кнопок"""
from tkinter import Frame, Label, Entry, Button, Checkbutton, IntVar, StringVar, messagebox, filedialog, Scrollbar, Canvas
from tkinter import ttk
from core.ini_editor import IniEditor as CoreIniEditor
from config.global_config import GlobalConfig
from utils.helpers import Tooltip
import psutil

class SettingsPanel(Frame):
    def __init__(self, parent, profile, **kwargs):
        super().__init__(parent, **kwargs)
        self.profile = profile
        self.ini_editor = CoreIniEditor(profile.server_path)
        self.ini_editor.ensure_default_configs()
        self._create_ui()
        # УБРАН ВЫЗОВ _create_cpu_affinity_section из __init__
    
    def _create_ui(self):
        # Верхняя панель с кнопками (как на скриншоте)
        top_btn_frame = Frame(self)
        top_btn_frame.pack(fill="x", padx=10, pady=(5, 10))
        
        Button(top_btn_frame, text="⬇️ Установить / Обновить", command=self._install_server, bg="#3498db", fg="white", width=20).pack(side="left", padx=5)
        Button(top_btn_frame, text="✓ Валидация", command=lambda: self._install_server(validate=True), bg="#9b59b6", fg="white", width=20).pack(side="left", padx=5)
        Button(top_btn_frame, text="💾 Сохранить настройки", command=self._save_settings, bg="#27ae60", fg="white", width=20).pack(side="right", padx=5)
        
        # Основной контейнер с прокруткой
        container = Frame(self)
        container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Канвас для прокрутки
        canvas = Canvas(container)
        canvas.pack(side="left", fill="both", expand=True)
        
        # Скроллбар
        scrollbar = Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        
        # Фрейм с настройками
        scroll_frame = Frame(canvas)
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        
        # Поддержка прокрутки колесом мыши
        def _on_mousewheel(event):
            canvas.yview_scroll(-1 * (event.delta // 120), "units")
        canvas.bind("<MouseWheel>", _on_mousewheel)
        canvas.bind("<Enter>", lambda e: canvas.focus_set())
        
        # Двухколонный макет
        self.left_column = Frame(scroll_frame)
        self.left_column.pack(side="left", fill="y", padx=(10, 5), pady=10)
        
        self.right_column = Frame(scroll_frame)
        self.right_column.pack(side="left", fill="y", padx=(5, 10), pady=10)
        
        # === ЛЕВАЯ КОЛОНКА ===
        # ОСНОВНЫЕ НАСТРОЙКИ
        self._create_section(
            self.left_column, 
            "Основные настройки",
            [
                ("Название сервера:", "name", "name_var", self.profile.settings.get("name", "Server1"),
                 "Уникальное имя сервера, отображаемое в списке серверов"),
                
                ("Папка установки:", "server_path", "server_path_var", self.profile.server_path,
                 "Папка, где будет установлен сервер. Пример: C:\\ARK-Servers\\Server1"),
            ]
        )
        
        # ПАРОЛИ
        self._create_section(
            self.left_column, 
            "Пароли",
            [
                ("Пароль админа:", "rcon_password", "admin_pwd_var", self.profile.settings.get("rcon_password", "adminpassword"),
                 "Пароль для выполнения административных команд через RCON"),
                
                ("Пароль сервера:", "server_password", "server_pwd_var", self.profile.settings.get("server_password", ""),
                 "Пароль для подключения игроков к серверу (если пустой — сервер публичный)"),
            ]
        )
        
        # ПРОИЗВОДИТЕЛЬНОСТЬ
        self._create_section(
            self.left_column, 
            "Производительность",
            [
                ("Макс. игроков:", "max_players", "max_players_var", str(self.profile.settings.get("max_players", 70)),
                 "Максимальное количество игроков на сервере (рекомендуется 70)"),
                
                ("Force Use Perf Threads", "force_perf_threads", "force_perf_threads_var", 
                 self.profile.settings.get("force_perf_threads", False),
                 "Использовать специальные потоки для производительности (рекомендуется для выделенных серверов)"),
                
                ("No Perf Threads", "no_perf_threads", "no_perf_threads_var", 
                 self.profile.settings.get("no_perf_threads", False),
                 "Отключить специальные потоки производительности"),
            ]
        )
        
        # НАСТРОЙКИ ДИНОЗАВРОВ
        self._create_section(
            self.left_column, 
            "Настройки динозавров",
            [
                ("No AI", "no_ai", "no_ai_var", 
                 self.profile.settings.get("no_ai", False),
                 "Отключить искусственный интеллект динозавров"),
                
                ("No Dinos", "no_dinos", "no_dinos_var", 
                 self.profile.settings.get("no_dinos", False),
                 "Отключить спавн динозавров"),
            ]
        )
        
        # === ПРАВАЯ КОЛОНКА ===
        # ПОРТЫ
        self._create_section(
            self.right_column, 
            "Порты",
            [
                ("Игровой порт:", "server_port", "game_port_var", str(self.profile.settings.get("server_port", 7777)),
                 "Основной порт для подключения игроков (1024-65535)"),
                
                ("Дополнительный порт:", "extra_port", "extra_port_var", str(int(self.profile.settings.get("server_port", 7777)) + 1),
                 "Порт для внутренней коммуникации сервера (автоматически рассчитывается)"),
                
                ("RCON порт:", "rcon_port", "rcon_port_var", str(self.profile.settings.get("rcon_port", 27020)),
                 "Порт для административного доступа через RCON (1024-65535)"),
                
                ("Query порт:", "query_port", "query_port_var", str(self.profile.settings.get("query_port", 27015)),
                 "Порт для запросов статуса сервера (1024-65535)"),
            ]
        )
        
        # КЛАСТЕРНЫЕ НАСТРОЙКИ
        self._create_section(
            self.right_column, 
            "Кластерные настройки",
            [
                ("Этот сервер является частью кластера", "is_cluster_node", "is_cluster_node_var", 
                 self.profile.settings.get("is_cluster_node", False), 
                 "Активируйте, если сервер должен обмениваться данными с другими серверами"),
                
                ("Cluster ID:", "cluster_id", "cluster_id_var", self.profile.settings.get("cluster_id", ""),
                 "Уникальный идентификатор кластера (должен быть одинаковым для всех серверов)"),
                
                ("AltSaveDirectoryName:", "alt_save_directory_name", "alt_save_var", 
                 self.profile.settings.get("alt_save_directory_name", self.profile.name),
                 "Уникальное имя для сохранения данных кластера (должно быть разным для каждого сервера)"),
            ]
        )
        
        # АНТИЧИТ И ЗАЩИТА
        self._create_section(
            self.right_column, 
            "Античит и защита",
            [
                ("Disable BattlEye", "disable_battleye", "disable_battleye_var", 
                 self.profile.settings.get("disable_battleye", False),
                 "Отключить систему защиты BattlEye (рекомендуется для локальных серверов)"),
                
                ("Disable Under Mesh Checking", "disable_under_mesh", "disable_under_mesh_var", 
                 self.profile.settings.get("disable_under_mesh", False),
                 "Отключить проверку нахождения под объектами (для предотвращения застревания игроков)"),
            ]
        )
        
        # CPU AFFINITY (Теперь создается ТОЛЬКО в _create_ui)
        self._create_cpu_affinity_section(self.right_column)
        
        # ПАРАМЕТРЫ ЗАПУСКА
        self._create_launch_params_section(self.left_column)
    
    def _create_cpu_affinity_section(self, parent):
        """Создать секцию CPU Affinity с адаптивным отображением"""
        section = Frame(parent, bg="#f8f9fa", relief="groove", borderwidth=1)
        section.pack(fill="x", padx=5, pady=(15, 5))
        
        Label(section, text="CPU Affinity", font=("Arial", 12, "bold"), bg="#f8f9fa").pack(anchor="w", padx=10, pady=5)
        
        # Чекбокс активации
        row = Frame(section, bg="#f8f9fa")
        row.pack(fill="x", padx=10, pady=3)
        
        self.enable_cpu_affinity_var = IntVar(value=1 if self.profile.settings.get("enable_cpu_affinity", False) else 0)
        self.affinity_cb = Checkbutton(
            row,
            text="Включить привязку к ядрам CPU",
            variable=self.enable_cpu_affinity_var,
            bg="#f8f9fa",
            font=("Arial", 10),
            command=self._toggle_cpu_cores
        )
        self.affinity_cb.pack(side="left")
        
        Tooltip(self.affinity_cb, "Активирует привязку процесса сервера к конкретным ядрам CPU для оптимизации производительности")
        
        # Контейнер для ядер
        self.cpu_cores_frame = Frame(section, bg="#f8f9fa")
        self.cpu_cores_frame.pack(fill="x", padx=10, pady=5)
        
        # Показываем/скрываем ядра в зависимости от состояния
        self._toggle_cpu_cores()
    
    def _toggle_cpu_cores(self):
        """Показать/скрыть чекбоксы ядер в зависимости от состояния"""
        if self.enable_cpu_affinity_var.get() == 1:
            # Показываем ядра
            self.cpu_cores_frame.pack(fill="x", padx=10, pady=5)
            
            # Создаем сетку чекбоксов
            cpu_count = psutil.cpu_count()
            grid_frame = Frame(self.cpu_cores_frame, bg="#f8f9fa")
            grid_frame.pack(fill="x")
            
            # Создаем фрейм для каждой строки
            self.cpu_core_vars = []
            for i in range(cpu_count):
                row_num = i // 4
                col_num = i % 4
                
                if i % 4 == 0:
                    row_frame = Frame(grid_frame, bg="#f8f9fa")
                    row_frame.pack(fill="x", pady=2)
                
                # Создаем чекбокс
                var = IntVar(value=1 if i in self.profile.settings.get("cpu_cores", []) else 0)
                self.cpu_core_vars.append(var)
                
                cb = Checkbutton(
                    row_frame,
                    text=f"Ядро {i}",
                    variable=var,
                    bg="#f8f9fa",
                    font=("Arial", 9)
                )
                cb.pack(side="left", padx=5)
        else:
            # Скрываем ядра
            self.cpu_cores_frame.pack_forget()
    
    def _create_launch_params_section(self, parent):
        """Создать секцию параметров запуска"""
        section = Frame(parent, bg="#e8f4fc", relief="groove", borderwidth=1)
        section.pack(fill="x", padx=5, pady=(15, 5))
        
        Label(section, text="Параметры запуска", font=("Arial", 12, "bold"), bg="#e8f4fc", fg="#2980b9").pack(anchor="w", padx=10, pady=5)
        
        # Поле ввода параметров
        row = Frame(section, bg="#e8f4fc")
        row.pack(fill="x", padx=10, pady=3)
        Label(row, text="Command Line:", width=20, anchor="w", bg="#e8f4fc").pack(side="left")
        self.launch_params_var = StringVar(value=self.profile.settings.get("launch_params", "?DinoCountMultiplier=1.0 -NoHangDetection -game -server -log"))
        entry = Entry(row, textvariable=self.launch_params_var, width=40, font=("Consolas", 9))
        entry.pack(side="left", padx=5)
        Tooltip(entry, "Дополнительные параметры запуска сервера. Пример: ?DinoCountMultiplier=1.0 -NoHangDetection -game -server -log")
        
        # Пример использования
        example_frame = Frame(section, bg="#e8f4fc")
        example_frame.pack(fill="x", padx=10, pady=(0, 5))
        Label(example_frame, text="Пример:", font=("Arial", 9, "italic"), fg="#7f8c8d", bg="#e8f4fc").pack(side="left")
        Label(example_frame, text="?DinoCountMultiplier=1.0 -NoHangDetection -game -server -log", 
              font=("Consolas", 9), fg="#27ae60", bg="#e8f4fc", wraplength=300, justify="left").pack(side="left", padx=(5, 0))
    
    def _create_section(self, parent, title, fields):
        """Создать секцию настроек с заголовком и полями"""
        # Заголовок секции
        section_frame = Frame(parent, bg="#f8f9fa", relief="groove", borderwidth=1)
        section_frame.pack(fill="x", padx=5, pady=(15, 5))
        
        Label(
            section_frame,
            text=title,
            font=("Arial", 12, "bold"),
            bg="#f8f9fa"
        ).pack(anchor="w", padx=10, pady=5)
        
        # Поля в секции
        for label_text, key, var_name, default_value, tooltip in fields:
            row_frame = Frame(section_frame, bg="#f8f9fa")
            row_frame.pack(fill="x", padx=10, pady=3)
            
            # Для чекбоксов
            if isinstance(default_value, bool):
                var = IntVar(value=1 if default_value else 0)
                setattr(self, var_name, var)
                
                cb = Checkbutton(
                    row_frame,
                    text=label_text,
                    variable=var,
                    bg="#f8f9fa",
                    anchor="w"
                )
                cb.pack(side="left", padx=5)
                
                Tooltip(cb, tooltip)
            else:
                # Для текстовых полей
                Label(row_frame, text=label_text, width=25, anchor="w", bg="#f8f9fa").pack(side="left")
                var = StringVar(value=default_value)
                setattr(self, var_name, var)
                
                entry = Entry(row_frame, textvariable=var, width=30)
                entry.pack(side="left", padx=5)
                
                Tooltip(entry, tooltip)
    
    def _update_extra_port(self, *args):
        """Обновить дополнительный порт при изменении основного"""
        try:
            game_port = int(self.game_port_var.get())
            self.extra_port_var.set(str(game_port + 1))
        except:
            self.extra_port_var.set("")
    
    def _browse_path(self, var):
        path = filedialog.askdirectory(initialdir=var.get())
        if path:
            var.set(path)
    
    def _install_server(self, validate=False):
        from tkinter import Toplevel, Label, ttk, Frame, StringVar
        import threading
        
        progress_win = Toplevel(self)
        progress_win.title("Установка сервера" if not validate else "Валидация сервера")
        progress_win.geometry("400x150")
        progress_win.transient(self)
        progress_win.grab_set()
        
        frame = Frame(progress_win, padx=20, pady=20)
        frame.pack(fill="both", expand=True)
        
        Label(frame, text="Подготовка...", font=("Arial", 11)).pack(pady=5)
        progress = ttk.Progressbar(frame, mode="indeterminate")
        progress.pack(fill="x", pady=10)
        progress.start()
        
        status_var = StringVar(value="Начинаю установку SteamCMD...")
        Label(frame, textvariable=status_var, wraplength=350).pack(pady=5)
        
        def do_install():
            from core.steamcmd.installer import SteamCmdInstaller
            
            try:
                installer = SteamCmdInstaller(self.profile.server_path)
                status_var.set("Проверка SteamCMD...")
                progress_win.update()
                
                if not installer.is_steamcmd_installed():
                    status_var.set("Установка SteamCMD (1-2 минуты)...")
                    progress_win.update()
                    success, msg = installer.install_steamcmd()
                    if not success:
                        raise Exception(msg)
                
                status_var.set(f"{'Валидация' if validate else 'Установка'} сервера ARK ASA (10-30 минут)...")
                progress_win.update()
                
                success, msg = installer.install_server(validate=validate)
                
                progress_win.after(0, lambda: self._install_complete(progress_win, success, msg, validate))
            except Exception as e:
                progress_win.after(0, lambda: self._install_complete(progress_win, False, str(e), validate))
        
        threading.Thread(target=do_install, daemon=True).start()
    
    def _install_complete(self, progress_win, success, message, validate):
        progress_win.destroy()
        
        if success:
            messagebox.showinfo(
                "Готово",
                f"Сервер {'проверен' if validate else 'установлен'} успешно!\n"
                f"Путь: {self.profile.server_path}"
            )
        else:
            messagebox.showerror(
                "Ошибка",
                f"{'Валидация' if validate else 'Установка'} завершилась с ошибкой:\n{message}"
            )
    
    def _save_settings(self):
        try:
            game_port = int(self.game_port_var.get())
            rcon_port = int(self.rcon_port_var.get())
            query_port = int(self.query_port_var.get())
            max_players = int(self.max_players_var.get())
            
            if not (1024 <= game_port <= 65535):
                raise ValueError("Игровой порт должен быть от 1024 до 65535")
            if not (1024 <= rcon_port <= 65535):
                raise ValueError("RCON порт должен быть от 1024 до 65535")
            if not (1024 <= query_port <= 65535):
                raise ValueError("Query порт должен быть от 1024 до 65535")
            if not (1 <= max_players <= 70):
                raise ValueError("Макс. игроков должен быть от 1 до 70")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Неверные настройки:\n{str(e)}")
            return
        
        # Собираем список активных ядер CPU
        cpu_cores = []
        if self.enable_cpu_affinity_var.get() == 1:
            for i, var in enumerate(self.cpu_core_vars):
                if var.get() == 1:
                    cpu_cores.append(i)
        
        self.profile.settings.update({
            "name": self.name_var.get(),
            "server_path": self.server_path_var.get(),
            "server_port": game_port,
            "rcon_port": rcon_port,
            "query_port": query_port,
            "rcon_password": self.admin_pwd_var.get(),
            "server_password": self.server_pwd_var.get(),
            "is_cluster_node": bool(self.is_cluster_node_var.get()),
            "cluster_id": self.cluster_id_var.get(),
            "alt_save_directory_name": self.alt_save_var.get(),
            "max_players": max_players,
            "force_perf_threads": bool(self.force_perf_threads_var.get()),
            "no_perf_threads": bool(self.no_perf_threads_var.get()),
            "disable_battleye": bool(self.disable_battleye_var.get()),
            "disable_under_mesh": bool(self.disable_under_mesh_var.get()),
            "no_ai": bool(self.no_ai_var.get()),
            "no_dinos": bool(self.no_dinos_var.get()),
            "enable_cpu_affinity": bool(self.enable_cpu_affinity_var.get()),
            "cpu_cores": cpu_cores,
            "launch_params": self.launch_params_var.get()
        })
        self.profile.save()
        
        messagebox.showinfo("Успех", "Настройки сохранены!\nДля применения перезапустите сервер.")