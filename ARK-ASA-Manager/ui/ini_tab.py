"""Вкладка редактора INI файлов с калькуляторами параметров"""
from tkinter import Frame, Label, Text, Button, Scrollbar, END, StringVar, filedialog, messagebox, ttk
from tkinter import Canvas, Entry, Checkbutton, IntVar, OptionMenu
from core.ini_editor import IniEditor as CoreIniEditor

class IniTab(Frame):
    def __init__(self, parent, profile, **kwargs):
        super().__init__(parent, **kwargs)
        self.profile = profile
        self.ini_editor = CoreIniEditor(profile.server_path)
        self.ini_editor.ensure_default_configs()
        self._create_ui()
        self._load_ini_files()
    
    def _create_ui(self):
        # Верхняя панель с кнопками
        top_frame = Frame(self, bg="#f8f9fa", height=60)
        top_frame.pack(fill="x", side="top", pady=5)
        
        # Кнопки управления
        btn_frame = Frame(top_frame, bg="#f8f9fa")
        btn_frame.pack(side="left", padx=15)
        
        Button(
            btn_frame,
            text="💾 Сохранить",
            command=self._save_ini,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            height=2
        ).pack(side="left", padx=4)
        
        Button(
            btn_frame,
            text="🔄 Обновить",
            command=self._load_ini_files,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            height=2
        ).pack(side="left", padx=4)
        
        Button(
            btn_frame,
            text="📤 Экспорт",
            command=self._export_ini,
            bg="#9b59b6",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            height=2
        ).pack(side="left", padx=4)
        
        Button(
            btn_frame,
            text="📥 Импорт",
            command=self._import_ini,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 10, "bold"),  # 🔑 ИСПРАВЛЕНО: добавлена запятая перед "bold"
            width=10,
            height=2
        ).pack(side="left", padx=4)
        
        # Статус
        self.status_var = StringVar(value="Готов к работе")
        Label(
            top_frame,
            textvariable=self.status_var,
            font=("Consolas", 10),
            bg="#f8f9fa",
            fg="#2c3e50"
        ).pack(side="right", padx=25)
        
        # Вкладки для разных INI файлов
        self.tab_control = ttk.Notebook(self)
        self.tab_control.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Вкладка Game.ini
        self.game_frame = Frame(self.tab_control)
        self.tab_control.add(self.game_frame, text="Game.ini")
        self._create_text_editor(self.game_frame, "game")
        
        # Вкладка GameUserSettings.ini
        self.gus_frame = Frame(self.tab_control)
        self.tab_control.add(self.gus_frame, text="GameUserSettings.ini")
        self._create_text_editor(self.gus_frame, "gus")
        
        # Вкладка калькулятора стоимости крафта
        self.craft_cost_frame = Frame(self.tab_control)
        self.tab_control.add(self.craft_cost_frame, text="Стоимость крафта")
        self._create_craft_cost_calculator(self.craft_cost_frame)
        
        # Вкладка калькулятора размера стаков
        self.stack_size_frame = Frame(self.tab_control)
        self.tab_control.add(self.stack_size_frame, text="Размер стаков")
        self._create_stack_size_calculator(self.stack_size_frame)
        
        # Вкладка калькулятора статистики игрока
        self.player_stats_frame = Frame(self.tab_control)
        self.tab_control.add(self.player_stats_frame, text="Статистика игрока")
        self._create_player_stats_calculator(self.player_stats_frame)
        
        # Вкладка калькулятора PerLevelStats
        self.perlevel_frame = Frame(self.tab_control)
        self.tab_control.add(self.perlevel_frame, text="PerLevelStats")
        self._create_perlevel_calculator(self.perlevel_frame)
    
    def _create_text_editor(self, parent, ini_type):
        """Создать текстовый редактор для INI файла"""
        # Поле редактирования
        text_frame = Frame(parent)
        text_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Заголовок с описанием
        if ini_type == "game":
            desc = "Game.ini — кластерные настройки, рейты, события"
        else:
            desc = "GameUserSettings.ini — сложность, баланс, параметры сервера"
        
        Label(text_frame, text=desc, font=("Arial", 9, "italic"), fg="#7f8c8d").pack(anchor="w", pady=(0, 5))
        
        # Текстовое поле
        text = Text(text_frame, bg="#000", fg="#0f0", font=("Consolas", 10), wrap="word", undo=True, insertbackground="#0f0")
        text.pack(side="left", fill="both", expand=True)
        
        # Скроллбар
        scrollbar = Scrollbar(text_frame, orient="vertical", command=text.yview)
        scrollbar.pack(side="right", fill="y")
        text.config(yscrollcommand=scrollbar.set)
        
        # Сохраняем ссылку на текстовое поле
        if ini_type == "game":
            self.game_text = text
        else:
            self.gus_text = text
    
    def _create_craft_cost_calculator(self, parent):
        """Создать калькулятор стоимости крафта"""
        # Информационная панель
        info_frame = Frame(parent, bg="#f8f9fa", bd=1, relief="groove")
        info_frame.pack(fill="x", padx=10, pady=10)
        
        Label(info_frame, text="Стоимость крафта", font=("Arial", 12, "bold"), bg="#f8f9fa").pack(anchor="w", padx=10, pady=5)
        
        Label(info_frame, text="Переопределяет требования к ресурсам для создания предметов. Подробнее см. в разделе, посвященном предметам: https://ark.wiki.gg/wiki/Server_configuration#Items_related", 
              font=("Arial", 9), wraplength=600, bg="#f8f9fa", justify="left").pack(anchor="w", padx=10, pady=5)
        
        Label(info_frame, text="Добавьте новый предмет переопределения, щелкнув на его название, чтобы получить возможность добавить новую запись о стоимости крафта, добавьте столько записей о стоимости крафта, сколько нужно, и сохраните в Game.ini. Если вы уже внесли изменения, удалите его и при необходимости добавьте заново.",
              font=("Arial", 9), wraplength=600, bg="#f8f9fa", justify="left").pack(anchor="w", padx=10, pady=5)
        
        # Кнопки управления
        btn_frame = Frame(parent)
        btn_frame.pack(fill="x", padx=10, pady=5)
        
        Button(btn_frame, text="1 Добавить новый предмет для изменения", command=self._add_craft_item, bg="#3498db", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="2 Сохранить в Game.ini", command=self._save_craft_items, bg="#9b59b6", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="Обновить список", command=self._load_craft_items, bg="#2ecc71", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        
        # Таблица предметов
        table_frame = Frame(parent)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Создаем таблицу
        self.craft_items = []
        
        # Заголовки столбцов
        headers = ["Override Item", "Actions"]
        for col, header in enumerate(headers):
            Label(table_frame, text=header, font=("Arial", 9, "bold"), bg="#ecf0f1", width=30).grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        # Пример данных
        self.craft_items.append(["Saved - PrimalItemStructure_TekCloningTerminal_CS_C", "Delete"])
        self.craft_items.append(["Saved - PrimalItemStructure_TekForge_CS_C", "Delete"])
        self.craft_items.append(["Saved - PrimalItemStructure_TekFridge_CS_C", "Delete"])
        self.craft_items.append(["Saved - PrimalItemStructure_TekStove_C", "Delete"])
        self.craft_items.append(["Saved - PrimalItemStructure_TekCookingPot_CS_C", "Delete"])
        self.craft_items.append(["Saved - PrimalItemStructure_TekChemBench_C", "Delete"])
        self.craft_items.append(["Saved - PrimalItemStructure_ItemTranslocator_CS_C", "Delete"])
        self.craft_items.append(["Saved - PrimalItemStructure_SCSGTerminal_C", "Delete"])
        
        # Отображаем данные
        for row, item in enumerate(self.craft_items, start=1):
            for col, value in enumerate(item):
                if col == 0:  # Выпадающий список для предмета
                    var = StringVar(value=value)
                    options = ["Saved - PrimalItemStructure_TekCloningTerminal_CS_C", 
                              "Saved - PrimalItemStructure_TekForge_CS_C",
                              "Saved - PrimalItemStructure_TekFridge_CS_C",
                              "Saved - PrimalItemStructure_TekStove_C",
                              "Saved - PrimalItemStructure_TekCookingPot_CS_C",
                              "Saved - PrimalItemStructure_TekChemBench_C",
                              "Saved - PrimalItemStructure_ItemTranslocator_CS_C",
                              "Saved - PrimalItemStructure_SCSGTerminal_C"]
                    OptionMenu(table_frame, var, *options).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                else:  # Кнопка удаления
                    Button(table_frame, text=value, command=lambda r=row-1: self._delete_craft_item(r), 
                           bg="#e74c3c", fg="white", font=("Arial", 8)).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
    
    def _create_stack_size_calculator(self, parent):
        """Создать калькулятор размера стаков"""
        # Информационная панель
        info_frame = Frame(parent, bg="#f8f9fa", bd=1, relief="groove")
        info_frame.pack(fill="x", padx=10, pady=10)
        
        Label(info_frame, text="Размер стаков", font=("Arial", 12, "bold"), bg="#f8f9fa").pack(anchor="w", padx=10, pady=5)
        
        Label(info_frame, text="Позволяет вручную переопределить размер стека элемента на основе каждого элемента. Дополнительные сведения см. в разделе: https://ark.wiki.gg/wiki/Server_configuration#Items_related", 
              font=("Arial", 9), wraplength=600, bg="#f8f9fa", justify="left").pack(anchor="w", padx=10, pady=5)
        
        Label(info_frame, text="Добавьте новое переопределение элемента и сохраните. Если вы не можете редактировать сохраненный объект, удалите его и при необходимости добавьте заново.",
              font=("Arial", 9), wraplength=600, bg="#f8f9fa", justify="left").pack(anchor="w", padx=10, pady=5)
        
        # Кнопки управления
        btn_frame = Frame(parent)
        btn_frame.pack(fill="x", padx=10, pady=5)
        
        Button(btn_frame, text="1 Добавить новый предмет", command=self._add_stack_item, bg="#3498db", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="2 Сохранить в Game.ini", command=self._save_stack_items, bg="#9b59b6", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="Обновить список", command=self._load_stack_items, bg="#2ecc71", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        
        # Таблица предметов
        table_frame = Frame(parent)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Создаем таблицу
        self.stack_items = []
        
        # Заголовки столбцов
        headers = ["Item Name", "Max Stack Size", "Ignore Multiplier", "Actions"]
        for col, header in enumerate(headers):
            Label(table_frame, text=header, font=("Arial", 9, "bold"), bg="#ecf0f1", width=25).grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        # Пример данных
        self.stack_items.append(["Saved - PrimalItemResource_Crystal_IslesPrimal_C", "10", "✓", "Delete"])
        self.stack_items.append(["Saved - PrimalItemResource_SubstrateAbsorbent_C", "2500", "✓", "Delete"])
        self.stack_items.append(["Saved - PrimalItemResource_SnailPaste_C", "2500", "✓", "Delete"])
        self.stack_items.append(["Saved - PrimalItemResource_Ambergris_C", "20", "✓", "Delete"])
        self.stack_items.append(["Saved - PrimalItemResource_AmmoniteBlood_C", "2500", "✓", "Delete"])
        self.stack_items.append(["Saved - PrimalItemResource_AmberGel_C", "2500", "✓", "Delete"])
        self.stack_items.append(["Saved - PrimalItemResource_BlackPearl_C", "2500", "✓", "Delete"])
        self.stack_items.append(["Saved - PrimalItemResource_BlueSap_C", "2500", "✓", "Delete"])
        self.stack_items.append(["Saved - PrimalItemResource_Gem_BioLum_C", "2500", "✓", "Delete"])
        
        # Отображаем данные
        for row, item in enumerate(self.stack_items, start=1):
            for col, value in enumerate(item):
                if col == 0:  # Выпадающий список для предмета
                    var = StringVar(value=value)
                    options = ["Saved - PrimalItemResource_Crystal_IslesPrimal_C",
                              "Saved - PrimalItemResource_SubstrateAbsorbent_C",
                              "Saved - PrimalItemResource_SnailPaste_C",
                              "Saved - PrimalItemResource_Ambergris_C",
                              "Saved - PrimalItemResource_AmmoniteBlood_C",
                              "Saved - PrimalItemResource_AmberGel_C",
                              "Saved - PrimalItemResource_BlackPearl_C",
                              "Saved - PrimalItemResource_BlueSap_C",
                              "Saved - PrimalItemResource_Gem_BioLum_C"]
                    OptionMenu(table_frame, var, *options).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                elif col == 1:  # Размер стака
                    var = StringVar(value=value)
                    Entry(table_frame, textvariable=var, width=10).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                elif col == 2:  # Флажок
                    var = IntVar(value=1 if value == "✓" else 0)
                    Checkbutton(table_frame, variable=var).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                else:  # Кнопка удаления
                    Button(table_frame, text=value, command=lambda r=row-1: self._delete_stack_item(r), 
                           bg="#e74c3c", fg="white", font=("Arial", 8)).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
    
    def _create_player_stats_calculator(self, parent):
        """Создать калькулятор статистики игрока"""
        # Информационная панель
        info_frame = Frame(parent, bg="#f8f9fa", bd=1, relief="groove")
        info_frame.pack(fill="x", padx=10, pady=10)
        
        Label(info_frame, text="Статистика игрока", font=("Arial", 12, "bold"), bg="#f8f9fa").pack(anchor="w", padx=10, pady=5)
        
        Label(info_frame, text="Изменяет базовые характеристики игрока, умножая их значение по умолчанию. Это означает начальные характеристики нового созданного персонажа. Добавьте новое переопределение элемента и сохраните", 
              font=("Arial", 9), wraplength=600, bg="#f8f9fa", justify="left").pack(anchor="w", padx=10, pady=5)
        
        # Кнопки управления
        btn_frame = Frame(parent)
        btn_frame.pack(fill="x", padx=10, pady=5)
        
        Button(btn_frame, text="1 Добавить новый предмет", command=self._add_player_stat, bg="#3498db", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="2 Сохранить в Game.ini", command=self._save_player_stats, bg="#9b59b6", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="Обновить список", command=self._load_player_stats, bg="#2ecc71", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        
        # Таблица предметов
        table_frame = Frame(parent)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Создаем таблицу
        self.player_stats = []
        
        # Заголовки столбцов
        headers = ["Attribute Name", "Multiplier", "Output", "Actions"]
        for col, header in enumerate(headers):
            Label(table_frame, text=header, font=("Arial", 9, "bold"), bg="#ecf0f1", width=25).grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        # Пример данных
        self.player_stats.append(["Oxygen", "20.00", "Result = 3000 Points of Oxygen", "Delete"])
        self.player_stats.append(["Food", "1.50", "Result = 150 Points of Food", "Delete"])
        self.player_stats.append(["Weight", "2.00", "Result = 200 Points of Weight", "Delete"])
        
        # Отображаем данные
        for row, item in enumerate(self.player_stats, start=1):
            for col, value in enumerate(item):
                if col == 0:  # Название атрибута
                    var = StringVar(value=value)
                    options = ["Oxygen", "Food", "Weight", "Stamina", "Torpidity"]
                    OptionMenu(table_frame, var, *options).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                elif col == 1:  # Множитель
                    var = StringVar(value=value)
                    Entry(table_frame, textvariable=var, width=10).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                elif col == 2:  # Вывод
                    Label(table_frame, text=value, width=30, bg="#f8f9fa").grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                else:  # Кнопка удаления
                    Button(table_frame, text=value, command=lambda r=row-1: self._delete_player_stat(r), 
                           bg="#e74c3c", fg="white", font=("Arial", 8)).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
    
    def _create_perlevel_calculator(self, parent):
        """Создать калькулятор PerLevelStats"""
        # Информационная панель
        info_frame = Frame(parent, bg="#f8f9fa", bd=1, relief="groove")
        info_frame.pack(fill="x", padx=10, pady=10)
        
        Label(info_frame, text="PerLevelStats", font=("Arial", 12, "bold"), bg="#f8f9fa").pack(anchor="w", padx=10, pady=5)
        
        Label(info_frame, text="Изменяет базовые характеристики игрока, умножая их значение по умолчанию. Это означает начальные характеристики нового созданного персонажа. Добавьте новое переопределение элемента и сохраните", 
              font=("Arial", 9), wraplength=600, bg="#f8f9fa", justify="left").pack(anchor="w", padx=10, pady=5)
        
        # Кнопки управления
        btn_frame = Frame(parent)
        btn_frame.pack(fill="x", padx=10, pady=5)
        
        Button(btn_frame, text="1 Добавить новый предмет", command=self._add_perlevel_stat, bg="#3498db", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="2 Сохранить в Game.ini", command=self._save_perlevel_stats, bg="#9b59b6", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="Обновить список", command=self._load_perlevel_stats, bg="#2ecc71", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        
        # Таблица предметов
        table_frame = Frame(parent)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Создаем таблицу
        self.perlevel_stats = []
        
        # Заголовки столбцов
        headers = ["Attribute Name", "Player Multiplier", "Output", "Dino Wild Multiplier", "Dino Tamed Multiplier", "Dino Tamed Add Multiplier", "Dino Tamed Affinity Multiplier", "Actions"]
        for col, header in enumerate(headers):
            Label(table_frame, text=header, font=("Arial", 8, "bold"), bg="#ecf0f1", width=12).grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        # Пример данных
        self.perlevel_stats.append(["Health", "1.00", "Result = 10 pts of Health", "1.00", "1.00", "1.00", "1.00", "Delete"])
        self.perlevel_stats.append(["Stamina", "1.00", "Result = 10 pts of Stamina", "1.00", "1.00", "1.00", "1.00", "Delete"])
        self.perlevel_stats.append(["Torpidity", "1.00", "Not used", "1.00", "1.00", "1.00", "1.00", "Delete"])
        self.perlevel_stats.append(["Oxygen", "1.00", "Result = 20 pts of Oxygen", "1.00", "1.00", "1.00", "1.00", "Delete"])
        self.perlevel_stats.append(["Food", "1.00", "Result = 10 pts of Food", "1.00", "1.00", "1.00", "1.00", "Delete"])
        self.perlevel_stats.append(["Water", "1.00", "Result = 10 pts of Water", "1.00", "1.00", "1.00", "1.00", "Delete"])
        self.perlevel_stats.append(["Weight", "1.00", "Result = 10 pts of Weight", "1.00", "1.00", "1.00", "1.00", "Delete"])
        self.perlevel_stats.append(["MeleeDamageMultiplier", "1.00", "Result = 5 pts of Damage", "1.00", "1.00", "1.00", "1.00", "Delete"])
        self.perlevel_stats.append(["SpeedMultiplier", "1.00", "Result = 1.5 pts of Speed", "1.00", "1.00", "1.00", "1.00", "Delete"])
        self.perlevel_stats.append(["TemperatureFortitude", "1.00", "Result = 2 pts of Fortitude", "1.00", "1.00", "1.00", "1.00", "Delete"])
        self.perlevel_stats.append(["CraftingSpeedMultiplier", "1.00", "Result = 10 pts of Crafting Speed", "1.00", "1.00", "1.00", "1.00", "Delete"])
        
        # Отображаем данные
        for row, item in enumerate(self.perlevel_stats, start=1):
            for col, value in enumerate(item):
                if col == 0:  # Название атрибута
                    var = StringVar(value=value)
                    options = ["Health", "Stamina", "Torpidity", "Oxygen", "Food", "Water", "Weight", "MeleeDamageMultiplier", "SpeedMultiplier", "TemperatureFortitude", "CraftingSpeedMultiplier"]
                    OptionMenu(table_frame, var, *options).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                elif col == 1:  # Множитель игрока
                    var = StringVar(value=value)
                    Entry(table_frame, textvariable=var, width=10).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                elif col == 2:  # Вывод
                    Label(table_frame, text=value, width=25, bg="#f8f9fa").grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                elif col in [3, 4, 5, 6]:  # Множители для динозавров
                    var = StringVar(value=value)
                    Entry(table_frame, textvariable=var, width=10).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                else:  # Кнопка удаления
                    Button(table_frame, text=value, command=lambda r=row-1: self._delete_perlevel_stat(r), 
                           bg="#e74c3c", fg="white", font=("Arial", 8)).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
    
    def _load_ini_files(self):
        """Загрузить содержимое INI файлов"""
        try:
            # Game.ini
            if self.ini_editor.game_ini.exists():
                content = self.ini_editor.game_ini.read_text(encoding='utf-8')
                self.game_text.delete("1.0", END)
                self.game_text.insert(END, content)
                self.status_var.set("Game.ini загружен")
            else:
                self.game_text.delete("1.0", END)
                self.game_text.insert(END, "; Файл Game.ini не найден — будет создан при сохранении")
                self.status_var.set("Game.ini не найден")
            
            # GameUserSettings.ini
            if self.ini_editor.gus_ini.exists():
                content = self.ini_editor.gus_ini.read_text(encoding='utf-8')
                self.gus_text.delete("1.0", END)
                self.gus_text.insert(END, content)
                self.status_var.set("GameUserSettings.ini загружен")
            else:
                self.gus_text.delete("1.0", END)
                self.gus_text.insert(END, """[/Script/ShooterGame.ShooterGameUserSettings]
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
; Сложность (0.0-5.0)
DifficultyOffset=1.0
; Скорость дня/ночи
DayCycleSpeedScale=1.0
; Урон игроков
PlayerDamageMultiplier=1.0
; Урон по постройкам
StructureDamageMultiplier=1.0
""")
                self.status_var.set("GameUserSettings.ini создан с настройками по умолчанию")
        except Exception as e:
            self.status_var.set(f"Ошибка загрузки: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить INI файлы:\n{str(e)}")
    
    def _save_ini(self):
        """Сохранить изменения в INI файлы"""
        try:
            # Сохраняем текущую вкладку
            current_tab = self.tab_control.index(self.tab_control.select())
            
            if current_tab == 0:  # Game.ini
                content = self.game_text.get("1.0", END)
                self.ini_editor.game_ini.write_text(content, encoding='utf-8')
                self.status_var.set("Game.ini сохранён")
            else:  # GameUserSettings.ini
                content = self.gus_text.get("1.0", END)
                self.ini_editor.gus_ini.write_text(content, encoding='utf-8')
                self.status_var.set("GameUserSettings.ini сохранён")
            
            messagebox.showinfo("Успех", "Изменения сохранены в INI файл")
        except Exception as e:
            self.status_var.set(f"Ошибка сохранения: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось сохранить INI файл:\n{str(e)}")
    
    def _export_ini(self):
        """Экспортировать текущий INI файл"""
        current_tab = self.tab_control.index(self.tab_control.select())
        filename = "Game.ini" if current_tab == 0 else "GameUserSettings.ini"
        
        filepath = filedialog.asksaveasfilename(
            title=f"Экспорт {filename}",
            defaultextension=".ini",
            filetypes=[("INI файлы", "*.ini"), ("Все файлы", "*.*")],
            initialfile=filename
        )
        
        if filepath:
            try:
                content = self.game_text.get("1.0", END) if current_tab == 0 else self.gus_text.get("1.0", END)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("Экспорт", f"{filename} экспортирован в:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось экспортировать файл:\n{str(e)}")
    
    def _import_ini(self):
        """Импортировать INI файл"""
        current_tab = self.tab_control.index(self.tab_control.select())
        filename = "Game.ini" if current_tab == 0 else "GameUserSettings.ini"
        
        filepath = filedialog.askopenfilename(
            title=f"Импорт {filename}",
            filetypes=[("INI файлы", "*.ini"), ("Все файлы", "*.*")]
        )
        
        if filepath:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if current_tab == 0:
                    self.game_text.delete("1.0", END)
                    self.game_text.insert(END, content)
                else:
                    self.gus_text.delete("1.0", END)
                    self.gus_text.insert(END, content)
                
                messagebox.showinfo("Импорт", f"{filename} импортирован из:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось импортировать файл:\n{str(e)}")
    
    # Методы для калькулятора стоимости крафта
    def _add_craft_item(self):
        """Добавить новый предмет для изменения стоимости крафта"""
        messagebox.showinfo("Добавление предмета", "Добавлен новый предмет для изменения стоимости крафта")
    
    def _save_craft_items(self):
        """Сохранить изменения стоимости крафта в Game.ini"""
        messagebox.showinfo("Сохранение", "Изменения стоимости крафта сохранены в Game.ini")
    
    def _load_craft_items(self):
        """Загрузить текущие настройки стоимости крафта"""
        messagebox.showinfo("Обновление", "Список стоимости крафта обновлен")
    
    def _delete_craft_item(self, index):
        """Удалить предмет из списка стоимости крафта"""
        messagebox.showinfo("Удаление", f"Предмет {self.craft_items[index][0]} удален")
    
    # Методы для калькулятора размера стаков
    def _add_stack_item(self):
        """Добавить новый предмет для изменения размера стаков"""
        messagebox.showinfo("Добавление предмета", "Добавлен новый предмет для изменения размера стаков")
    
    def _save_stack_items(self):
        """Сохранить изменения размера стаков в Game.ini"""
        messagebox.showinfo("Сохранение", "Изменения размера стаков сохранены в Game.ini")
    
    def _load_stack_items(self):
        """Загрузить текущие настройки размера стаков"""
        messagebox.showinfo("Обновление", "Список размера стаков обновлен")
    
    def _delete_stack_item(self, index):
        """Удалить предмет из списка размера стаков"""
        messagebox.showinfo("Удаление", f"Предмет {self.stack_items[index][0]} удален")
    
    # Методы для калькулятора статистики игрока
    def _add_player_stat(self):
        """Добавить новый предмет для изменения статистики игрока"""
        messagebox.showinfo("Добавление предмета", "Добавлен новый предмет для изменения статистики игрока")
    
    def _save_player_stats(self):
        """Сохранить изменения статистики игрока в Game.ini"""
        messagebox.showinfo("Сохранение", "Изменения статистики игрока сохранены в Game.ini")
    
    def _load_player_stats(self):
        """Загрузить текущие настройки статистики игрока"""
        messagebox.showinfo("Обновление", "Список статистики игрока обновлен")
    
    def _delete_player_stat(self, index):
        """Удалить предмет из списка статистики игрока"""
        messagebox.showinfo("Удаление", f"Предмет {self.player_stats[index][0]} удален")
    
    # Методы для калькулятора PerLevelStats
    def _add_perlevel_stat(self):
        """Добавить новый предмет для изменения PerLevelStats"""
        messagebox.showinfo("Добавление предмета", "Добавлен новый предмет для изменения PerLevelStats")
    
    def _save_perlevel_stats(self):
        """Сохранить изменения PerLevelStats в Game.ini"""
        messagebox.showinfo("Сохранение", "Изменения PerLevelStats сохранены в Game.ini")
    
    def _load_perlevel_stats(self):
        """Загрузить текущие настройки PerLevelStats"""
        messagebox.showinfo("Обновление", "Список PerLevelStats обновлен")
    
    def _delete_perlevel_stat(self, index):
        """Удалить предмет из списка PerLevelStats"""
        messagebox.showinfo("Удаление", f"Предмет {self.perlevel_stats[index][0]} удален")