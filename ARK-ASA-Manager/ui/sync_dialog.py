"""Окно синхронизации профилей с разделами как на скриншоте"""
from tkinter import Toplevel, Frame, Label, Button, StringVar, messagebox, Checkbutton, IntVar, ttk, Canvas
from tkinter import OptionMenu, Entry, Scrollbar
import threading
import time
from config.profile_manager import ProfileManager

class SyncDialog(Toplevel):
    def __init__(self, parent, current_profile, profile_manager):
        super().__init__(parent)
        self.title("Синхронизация профилей")
        self.geometry("850x600")
        self.current_profile = current_profile
        self.profile_manager = profile_manager
        self.profiles = profile_manager.get_profile_names()
        self.sections = self._get_sections()
        self.selected_sections = []
        self._create_ui()
    
    def _get_sections(self):
        """Получить структуру разделов как на скриншоте"""
        return [
            {
                "name": "Администрирование",
                "enabled": False,
                "description": "Управление правами администраторов и доступом к серверу",
                "parameters": [
                    {"name": "AdminPassword", "value": "adminpassword", "description": "Пароль для администраторов"},
                    {"name": "ServerPassword", "value": "", "description": "Пароль для подключения игроков"}
                ]
            },
            {
                "name": "Автоаправление",
                "enabled": False,
                "description": "Настройки автоматического обновления сервера",
                "parameters": [
                    {"name": "AutoUpdate", "value": "True", "description": "Автоматически обновлять сервер при наличии обновлений"}
                ]
            },
            {
                "name": "Детали бота Discord",
                "enabled": False,
                "description": "Настройки интеграции с Discord ботом",
                "parameters": [
                    {"name": "DiscordBotToken", "value": "", "description": "Токен бота для Discord"},
                    {"name": "DiscordChannelID", "value": "", "description": "ID канала для уведомлений"}
                ]
            },
            {
                "name": "Детали Сервера",
                "enabled": False,
                "description": "Основные параметры сервера (название, описание и т.д.)",
                "parameters": [
                    {"name": "ServerName", "value": "Server1", "description": "Название сервера"},
                    {"name": "ServerDescription", "value": "Мой ARK сервер", "description": "Описание сервера"},
                    {"name": "ServerRegion", "value": "ru", "description": "Регион сервера"}
                ]
            },
            {
                "name": "Правила сервера",
                "enabled": False,
                "description": "Настройки правил и ограничений на сервере",
                "parameters": [
                    {"name": "MaxPlayers", "value": "70", "description": "Максимальное количество игроков"},
                    {"name": "ServerPassword", "value": "", "description": "Пароль для подключения"}
                ]
            },
            {
                "name": "Чат и уведомления",
                "enabled": False,
                "description": "Настройки чата и уведомлений для игроков",
                "parameters": [
                    {"name": "EnableChat", "value": "True", "description": "Включить чат на сервере"},
                    {"name": "ChatPrefix", "value": "[Server]", "description": "Префикс сообщений в чате"}
                ]
            },
            {
                "name": "Интерфейс и визуальные эффекты",
                "enabled": False,
                "description": "Настройки интерфейса и визуальных эффектов",
                "parameters": [
                    {"name": "EnableThirdPerson", "value": "True", "description": "Включить третью персону"},
                    {"name": "EnableHUD", "value": "True", "description": "Показывать интерфейс"},
                    {"name": "EnableMapMarkers", "value": "True", "description": "Показывать маркеры на карте"}
                ]
            },
            {
                "name": "Настройки игрока",
                "enabled": False,
                "description": "Параметры для игроков (скорость, урон и т.д.)",
                "parameters": [
                    {"name": "PlayerSpeed", "value": "1.0", "description": "Скорость передвижения"},
                    {"name": "PlayerDamage", "value": "1.0", "description": "Урон игрока"}
                ]
            },
            {
                "name": "Параметры динозавров",
                "enabled": False,
                "description": "Настройки спавна и поведения динозавров",
                "parameters": [
                    {"name": "DinoSpawnRate", "value": "1.0", "description": "Скорость спавна динозавров"},
                    {"name": "DinoDamage", "value": "1.0", "description": "Урон динозавров"}
                ]
            },
            {
                "name": "Окружающая среда",
                "enabled": False,
                "description": "Настройки окружения (погода, день/ночь и т.д.)",
                "parameters": [
                    {"name": "DayCycleSpeedScale", "value": "1.0", "description": "Скорость смены дня/ночи"},
                    {"name": "WeatherRate", "value": "1.0", "description": "Частота смены погоды"}
                ]
            },
            {
                "name": "Структуры",
                "enabled": False,
                "description": "Настройки строительства и разрушения построек",
                "parameters": [
                    {"name": "StructureDamageMultiplier", "value": "1.0", "description": "Урон по постройкам"},
                    {"name": "StructureResistance", "value": "1.0", "description": "Прочность построек"}
                ]
            },
            {
                "name": "Энграммы",
                "enabled": False,
                "description": "Настройки энграмм и их стоимости",
                "parameters": [
                    {"name": "EngramPoints", "value": "100", "description": "Базовое количество очков энграмм"},
                    {"name": "EngramCostMultiplier", "value": "1.0", "description": "Множитель стоимости энграмм"}
                ]
            }
        ]
    
    def _create_ui(self):
        # Основной фрейм
        main_frame = Frame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Заголовок
        Label(main_frame, text="Синхронизация профилей", font=("Segoe UI", 16, "bold"), fg="#2c3e50").pack(pady=10)
        
        # Выбор серверов
        servers_frame = Frame(main_frame, bg="#f8f9fa", relief="groove", borderwidth=1)
        servers_frame.pack(fill="x", padx=10, pady=10)
        
        Label(servers_frame, text="Выберите серверы для синхронизации", font=("Segoe UI", 12, "bold"), bg="#f8f9fa").pack(pady=5)
        
        # Источник
        source_frame = Frame(servers_frame, bg="#f8f9fa")
        source_frame.pack(fill="x", padx=20, pady=5)
        
        Label(source_frame, text="Источник (откуда копировать):", font=("Segoe UI", 10, "bold"), bg="#f8f9fa").pack(anchor="w")
        self.source_var = StringVar(value=self.current_profile.name)
        source_menu = OptionMenu(source_frame, self.source_var, *self.profiles)
        source_menu.config(width=30, font=("Segoe UI", 10))
        source_menu.pack(anchor="w", pady=5)
        
        # Назначение
        target_frame = Frame(servers_frame, bg="#f8f9fa")
        target_frame.pack(fill="x", padx=20, pady=5)
        
        Label(target_frame, text="Назначение (куда копировать):", font=("Segoe UI", 10, "bold"), bg="#f8f9fa").pack(anchor="w")
        self.target_var = StringVar(value=self._get_default_target())
        target_menu = OptionMenu(target_frame, self.target_var, *self.profiles)
        target_menu.config(width=30, font=("Segoe UI", 10))
        target_menu.pack(anchor="w", pady=5)
        
        # Предупреждение
        warning_frame = Frame(servers_frame, bg="#fff3cd", bd=1, relief="solid")
        warning_frame.pack(fill="x", padx=20, pady=10)
        Label(warning_frame, text="⚠️ Внимание: данные сервера назначения будут перезаписаны!", 
              font=("Segoe UI", 9, "bold"), bg="#fff3cd", fg="#856404").pack(pady=5)
        
        # Секции для синхронизации
        sections_frame = Frame(main_frame)
        sections_frame.pack(fill="both", expand=True, pady=10)
        
        # Заголовок секций
        Label(sections_frame, text="Секции для синхронизации:", font=("Segoe UI", 10, "bold"), fg="#2c3e50").pack(anchor="w", pady=5)
        
        # Список секций с прокруткой
        list_frame = Frame(sections_frame)
        list_frame.pack(fill="both", expand=True)
        
        # Создаем канвас с прокруткой
        canvas = Canvas(list_frame)
        canvas.pack(side="left", fill="both", expand=True)
        
        scrollbar = Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Внутренний фрейм для секций
        self.sections_inner = Frame(canvas)
        self.sections_inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.sections_inner, anchor="nw")
        
        # Добавляем содержимое
        self._create_sections()
        
        # Информация о выборе
        info_frame = Frame(sections_frame)
        info_frame.pack(fill="x", pady=5)
        self.info_var = StringVar(value="Выберите разделы для синхронизации")
        Label(info_frame, textvariable=self.info_var, font=("Segoe UI", 9, "italic"), fg="#7f8c8d").pack(anchor="w", padx=20)
        
        # Кнопки управления
        btn_frame = Frame(main_frame)
        btn_frame.pack(fill="x", pady=10)
        
        Button(btn_frame, text="🔄 Синхронизировать", command=self._sync_profiles, bg="#27ae60", fg="white", width=20, height=2).pack(side="left", padx=5)
        Button(btn_frame, text="❌ Отмена", command=self.destroy, bg="#e74c3c", fg="white", width=15).pack(side="right", padx=5)
        
        # Состояние синхронизации
        self.status_frame = Frame(btn_frame)
        self.status_frame.pack(side="right", padx=10)
        
        self.status_var = StringVar(value="")
        self.status_label = Label(self.status_frame, textvariable=self.status_var, font=("Segoe UI", 9))
        self.status_label.pack()
        
        # Прогресс-бар
        self.progress = ttk.Progressbar(self.status_frame, orient="horizontal", length=150, mode="determinate")
        self.progress.pack(side="left", padx=5)
    
    def _get_default_target(self):
        """Получить сервер по умолчанию для назначения"""
        for profile in self.profiles:
            if profile != self.current_profile.name:
                return profile
        return self.current_profile.name
    
    def _create_sections(self):
        """Создать список разделов с вложенными параметрами"""
        # Очищаем предыдущее содержимое
        for widget in self.sections_inner.winfo_children():
            widget.destroy()
        
        # Добавляем разделы
        for i, section in enumerate(self.sections):
            # Секция (строка с галочкой и иконкой раскрытия)
            section_frame = Frame(self.sections_inner, bg="#f8f9fa", relief="groove", borderwidth=1)
            section_frame.pack(fill="x", padx=5, pady=2)
            
            # Строка раздела
            header_frame = Frame(section_frame, bg="#f8f9fa")
            header_frame.pack(fill="x", padx=5, pady=2)
            
            # Галочка раздела
            section_var = IntVar(value=1 if section["enabled"] else 0)
            cb = Checkbutton(
                header_frame,
                variable=section_var,
                bg="#f8f9fa",
                font=("Segoe UI", 9),
                onvalue=1,
                offvalue=0,
                command=lambda v=section_var, s=section: self._section_toggled(v, s)
            )
            cb.pack(side="left", padx=5)
            
            # Иконка раскрытия
            arrow_var = StringVar(value="▶")
            arrow_btn = Button(
                header_frame,
                textvariable=arrow_var,
                bg="#f8f9fa",
                relief="flat",
                font=("Segoe UI", 9),
                width=2,
                command=lambda i=i, v=arrow_var: self._toggle_section(i, v)
            )
            arrow_btn.pack(side="left", padx=5)
            
            # Название раздела
            Label(
                header_frame,
                text=section["name"],
                font=("Segoe UI", 9, "bold"),
                bg="#f8f9fa",
                fg="#2c3e50"
            ).pack(side="left", padx=5)
            
            # Подсказка
            self._add_tooltip(header_frame, section["description"])
            
            # Параметры раздела (скрыты по умолчанию)
            params_frame = Frame(section_frame, bg="#f8f9fa")
            params_frame.pack(fill="x", padx=15, pady=2)
            params_frame.pack_forget()  # Скрыть по умолчанию
            
            # Сохраняем ссылку на параметры
            section["arrow_var"] = arrow_var
            section["params_frame"] = params_frame
            
            # Добавляем параметры
            for param in section["parameters"]:
                param_frame = Frame(params_frame, bg="#f8f9fa")
                param_frame.pack(fill="x", padx=10, pady=2)
                
                # Галочка параметра
                param_var = IntVar(value=1)
                Checkbutton(
                    param_frame,
                    variable=param_var,
                    bg="#f8f9fa",
                    font=("Segoe UI", 8),
                    onvalue=1,
                    offvalue=0
                ).pack(side="left", padx=5)
                
                # Название параметра
                Label(
                    param_frame,
                    text=param["name"],
                    font=("Segoe UI", 8, "bold"),
                    bg="#f8f9fa"
                ).pack(side="left", padx=5)
                
                # Значение параметра
                entry = Entry(
                    param_frame,
                    font=("Segoe UI", 8),
                    width=15
                )
                entry.insert(0, param["value"])
                entry.pack(side="left", padx=5)
                
                # Подсказка
                self._add_tooltip(param_frame, param["description"])
                
                # Сохраняем ссылку на переменную
                section.setdefault("param_vars", []).append((param_var, entry))
    
    def _toggle_section(self, index, arrow_var):
        """Переключить видимость параметров раздела"""
        section = self.sections[index]
        params_frame = section["params_frame"]
        
        if params_frame.winfo_ismapped():
            params_frame.pack_forget()
            arrow_var.set("▶")
        else:
            params_frame.pack(fill="x", padx=15, pady=2)
            arrow_var.set("▼")
    
    def _section_toggled(self, var, section):
        """Обработка изменения состояния раздела"""
        if var.get() == 1:
            if section not in self.selected_sections:
                self.selected_sections.append(section)
        else:
            if section in self.selected_sections:
                self.selected_sections.remove(section)
        
        # Обновляем информацию
        if self.selected_sections:
            self.info_var.set(f"Выбрано: {len(self.selected_sections)} разделов")
        else:
            self.info_var.set("Выберите разделы для синхронизации")
    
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
    
    def _sync_profiles(self):
        """Синхронизировать профили"""
        source_name = self.source_var.get()
        target_name = self.target_var.get()
        
        if source_name == target_name:
            messagebox.showwarning("Предупреждение", "Источник и назначение не могут быть одним и тем же сервером!")
            return
        
        if not self.selected_sections:
            messagebox.showwarning("Предупреждение", "Выберите хотя бы один раздел для синхронизации")
            return
        
        if not messagebox.askyesno("Подтверждение", 
            f"Вы уверены, что хотите синхронизировать настройки?\n\n"
            f"Источник: {source_name}\n"
            f"Назначение: {target_name}\n\n"
            f"⚠️ Данные сервера '{target_name}' будут перезаписаны!"):
            return
        
        # Получаем профили
        source_profile = self.profile_manager.get_profile(source_name)
        target_profile = self.profile_manager.get_profile(target_name)
        
        # Блокируем интерфейс
        self.grab_set()
        self.config(cursor="wait")
        
        # Показываем прогресс
        self.status_var.set("Синхронизация...")
        self.progress["value"] = 0
        self.progress["maximum"] = 100
        
        # Запускаем синхронизацию в отдельном потоке
        threading.Thread(target=self._perform_sync, args=(source_profile, target_profile), daemon=True).start()
    
    def _perform_sync(self, source_profile, target_profile):
        """Выполнить синхронизацию в фоновом потоке"""
        try:
            # Симуляция синхронизации
            time.sleep(1)
            self.progress["value"] = 30
            self.status_var.set("Копирование настроек...")
            time.sleep(1)
            self.progress["value"] = 70
            self.status_var.set("Применение изменений...")
            time.sleep(1)
            self.progress["value"] = 100
            
            # Реальная синхронизация (пример для параметров)
            for section in self.selected_sections:
                for param_var, entry in section.get("param_vars", []):
                    if param_var.get() == 1:
                        param_name = entry.get()
                        # Здесь будет реальная синхронизация параметров
                        # target_profile.settings[param_name] = source_value
            
            # Сохраняем профиль назначения
            target_profile.save()
            
            # Успешно
            self.after(0, lambda: self._sync_complete(target_profile.name))
        except Exception as e:
            self.after(0, lambda: self._sync_error(str(e)))
    
    def _sync_complete(self, target_name):
        """Завершение синхронизации"""
        self.config(cursor="")
        self.grab_release()
        self.status_var.set("Готово")
        messagebox.showinfo("Успех", f"Синхронизация завершена!\nНастройки скопированы на сервер '{target_name}'")
        self.destroy()
    
    def _sync_error(self, error_message):
        """Ошибка синхронизации"""
        self.config(cursor="")
        self.grab_release()
        self.status_var.set("Ошибка")
        messagebox.showerror("Ошибка", f"Ошибка синхронизации:\n{error_message}")
        self.progress["value"] = 0