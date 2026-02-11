"""Калькулятор размера стаков для предметов"""
from tkinter import Frame, Label, Entry, Checkbutton, IntVar, StringVar, Button, messagebox
from tkinter import ttk
from .base_tab import BaseIniTab

class StackSizeTab(BaseIniTab):
    def __init__(self, parent, profile, **kwargs):
        super().__init__(parent, profile, "Размер стаков", **kwargs)
        self.items = []
        self._create_content()
        self._load_config()
    
    def _create_content(self):
        # Информация
        info_frame = Frame(self, bg="#f8f9fa", bd=1, relief="groove")
        info_frame.pack(fill="x", padx=10, pady=10)
        
        Label(info_frame, text="Размер стаков", font=("Arial", 12, "bold"), bg="#f8f9fa").pack(anchor="w", padx=10, pady=5)
        Label(info_frame, text="Позволяет вручную переопределить размер стека элемента. Дополнительные сведения: https://ark.wiki.gg/wiki/Server_configuration#Items_related", 
              font=("Arial", 9), wraplength=600, bg="#f8f9fa", justify="left").pack(anchor="w", padx=10, pady=5)
        
        # Кнопки
        btn_frame = Frame(self)
        btn_frame.pack(fill="x", padx=10, pady=5)
        
        Button(btn_frame, text="➕ Добавить предмет", command=self._add_item, bg="#3498db", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="🗑 Очистить всё", command=self._clear_all, bg="#e74c3c", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        
        # Таблица
        table_frame = Frame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Заголовки
        headers = ["Item Class String", "Max Quantity", "Ignore Multiplier", "Действия"]
        for col, header in enumerate(headers):
            width = 25 if col == 0 else 12
            Label(table_frame, text=header, font=("Arial", 9, "bold"), bg="#ecf0f1", width=width).grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        self.table_frame = table_frame
    
    def _add_item(self, item_class="", max_qty=100, ignore_mult=False):
        row = len(self.items) + 1
        
        # Item Class String
        item_var = StringVar(value=item_class or "PrimalItemResource_Stone_C")
        item_entry = Entry(self.table_frame, textvariable=item_var, width=25)
        item_entry.grid(row=row, column=0, sticky="nsew", padx=1, pady=1)
        
        # Max Quantity
        qty_var = StringVar(value=str(max_qty))
        qty_entry = Entry(self.table_frame, textvariable=qty_var, width=10)
        qty_entry.grid(row=row, column=1, sticky="nsew", padx=1, pady=1)
        
        # Ignore Multiplier
        ignore_var = IntVar(value=1 if ignore_mult else 0)
        ignore_cb = Checkbutton(self.table_frame, variable=ignore_var)
        ignore_cb.grid(row=row, column=2, sticky="nsew", padx=1, pady=1)
        
        # Кнопка удаления
        del_btn = Button(self.table_frame, text="🗑", command=lambda r=row-1: self._delete_item(r), 
                        bg="#e74c3c", fg="white", width=4)
        del_btn.grid(row=row, column=3, sticky="nsew", padx=1, pady=1)
        
        self.items.append({
            "item_var": item_var,
            "qty_var": qty_var,
            "ignore_var": ignore_var,
            "row": row
        })
    
    def _delete_item(self, index):
        if index < len(self.items):
            item = self.items.pop(index)
            # Удаляем виджеты из таблицы
            for col in range(4):
                widget = self.table_frame.grid_slaves(row=item["row"], column=col)
                if widget:
                    widget[0].destroy()
            # Перерисовываем таблицу
            self._rebuild_table()
    
    def _rebuild_table(self):
        """Перестроить таблицу после удаления элемента"""
        # Сохраняем текущие данные
        data = [(item["item_var"].get(), item["qty_var"].get(), item["ignore_var"].get()) for item in self.items]
        
        # Очищаем таблицу (кроме заголовков)
        for widget in self.table_frame.winfo_children():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()
        
        # Пересоздаём элементы
        self.items = []
        for item_class, max_qty, ignore_mult in data:
            self._add_item(item_class, max_qty, ignore_mult)
    
    def _clear_all(self):
        if messagebox.askyesno("Подтверждение", "Очистить все настройки размера стаков?"):
            for widget in self.table_frame.winfo_children():
                if int(widget.grid_info()["row"]) > 0:
                    widget.destroy()
            self.items = []
    
    def _do_save(self):
        """Сохранить конфигурацию в формате ConfigOverrideItemMaxQuantity"""
        config_lines = []
        for item in self.items:
            item_class = item["item_var"].get().strip()
            if not item_class:
                continue
            
            try:
                max_qty = int(item["qty_var"].get())
            except:
                max_qty = 100
            
            ignore_mult = item["ignore_var"].get()
            
            line = f'ConfigOverrideItemMaxQuantity=(ItemClassString="{item_class}",Quantity=(MaxItemQuantity={max_qty},bIgnoreMultiplier={str(ignore_mult).lower()}))'
            config_lines.append(line)
        
        # Читаем текущий Game.ini
        content = self.ini_editor.game_ini.read_text(encoding='utf-8') if self.ini_editor.game_ini.exists() else ""
        
        # Удаляем старые настройки стаков
        lines = content.splitlines()
        new_lines = []
        skip = False
        
        for line in lines:
            if line.strip().startswith("ConfigOverrideItemMaxQuantity="):
                skip = True
            elif skip and line.strip().startswith("ConfigOverrideItemMaxQuantity="):
                skip = True
            else:
                skip = False
                new_lines.append(line)
        
        # Добавляем новые настройки в секцию [/script/shootergame.shootergamemode]
        section_found = False
        output_lines = []
        for line in new_lines:
            output_lines.append(line)
            if line.strip().lower() == "[/script/shootergame.shootergamemode]":
                section_found = True
                # Добавляем все новые настройки после секции
                output_lines.extend(config_lines)
        
        # Если секции нет — создаём её
        if not section_found and config_lines:
            output_lines.append("")
            output_lines.append("[/script/shootergame.shootergamemode]")
            output_lines.extend(config_lines)
        
        # Сохраняем
        self.ini_editor.game_ini.write_text("\n".join(output_lines), encoding='utf-8')
    
    def _do_load(self):
        """Загрузить конфигурацию из Game.ini"""
        if not self.ini_editor.game_ini.exists():
            return
        
        content = self.ini_editor.game_ini.read_text(encoding='utf-8')
        lines = content.splitlines()
        
        # Очищаем текущую таблицу
        for widget in self.table_frame.winfo_children():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()
        self.items = []
        
        # Ищем настройки стаков
        for line in lines:
            if line.strip().startswith("ConfigOverrideItemMaxQuantity="):
                # Парсим строку
                try:
                    # Извлекаем ItemClassString
                    start = line.find('ItemClassString="') + len('ItemClassString="')
                    end = line.find('"', start)
                    item_class = line[start:end]
                    
                    # Извлекаем MaxItemQuantity
                    start = line.find('MaxItemQuantity=') + len('MaxItemQuantity=')
                    end = line.find(',', start)
                    if end == -1:
                        end = line.find(')', start)
                    max_qty = int(line[start:end])
                    
                    # Извлекаем bIgnoreMultiplier
                    start = line.find('bIgnoreMultiplier=') + len('bIgnoreMultiplier=')
                    end = line.find(')', start)
                    ignore_mult = line[start:end].lower() == "true"
                    
                    # Добавляем в таблицу
                    self._add_item(item_class, max_qty, ignore_mult)
                except:
                    continue
    
    def _populate_examples(self):
        """Заполнить примерами из запроса"""
        examples = [
            ("PrimalItemResource_Crystal_IslesPrimal_C", 10, True),
            ("PrimalItemResource_SubstrateAbsorbent_C", 2500, True),
            ("PrimalItemResource_SnailPaste_C", 2500, True),
            ("PrimalItemResource_Ambergris_C", 20, True),
            ("PrimalItemResource_AmmoniteBlood_C", 2500, True),
            ("PrimalItemResource_AnglerGel_C", 2500, True),
            ("PrimalItemResource_BlackPearl_C", 2500, True),
            ("PrimalItemResource_BlueSap_C", 2500, True),
            ("PrimalItemResource_Gem_BioLum_C", 2500, True),
            ("PrimalItemResource_ChitinPaste_C", 2500, True),
            ("PrimalItemResource_Charcoal_C", 2500, True),
        ]
        
        for item_class, max_qty, ignore_mult in examples:
            self._add_item(item_class, max_qty, ignore_mult)