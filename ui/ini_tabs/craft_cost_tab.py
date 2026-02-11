"""Калькулятор стоимости крафта"""
from tkinter import Frame, Label, Entry, StringVar, Button, messagebox
from tkinter import ttk
from .base_tab import BaseIniTab

class CraftCostTab(BaseIniTab):
    def __init__(self, parent, profile, **kwargs):
        super().__init__(parent, profile, "Стоимость крафта", **kwargs)
        self.items = []
        self._create_content()
        self._load_config()
    
    def _create_content(self):
        info_frame = Frame(self, bg="#f8f9fa", bd=1, relief="groove")
        info_frame.pack(fill="x", padx=10, pady=10)
        
        Label(info_frame, text="Стоимость крафта", font=("Arial", 12, "bold"), bg="#f8f9fa").pack(anchor="w", padx=10, pady=5)
        Label(info_frame, text="Переопределяет требования к ресурсам для создания предметов", 
              font=("Arial", 9), wraplength=600, bg="#f8f9fa", justify="left").pack(anchor="w", padx=10, pady=5)
        
        btn_frame = Frame(self)
        btn_frame.pack(fill="x", padx=10, pady=5)
        
        Button(btn_frame, text="➕ Добавить предмет", command=self._add_item, bg="#3498db", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="🗑 Очистить всё", command=self._clear_all, bg="#e74c3c", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        
        table_frame = Frame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        headers = ["Item Class String", "Resource Type", "Quantity", "Exact Type", "Действия"]
        for col, header in enumerate(headers):
            width = 20 if col == 0 else 10
            Label(table_frame, text=header, font=("Arial", 9, "bold"), bg="#ecf0f1", width=width).grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        self.table_frame = table_frame
    
    def _add_item(self, item_class="", res_type="", qty=1.0, exact=False):
        row = len(self.items) + 1
        
        item_var = StringVar(value=item_class or "PrimalItemStructure_TekForge_C")
        Entry(self.table_frame, textvariable=item_var, width=20).grid(row=row, column=0, sticky="nsew", padx=1, pady=1)
        
        res_var = StringVar(value=res_type or "PrimalItemResource_MetalIngot_C")
        Entry(self.table_frame, textvariable=res_var, width=15).grid(row=row, column=1, sticky="nsew", padx=1, pady=1)
        
        qty_var = StringVar(value=str(qty))
        Entry(self.table_frame, textvariable=qty_var, width=8).grid(row=row, column=2, sticky="nsew", padx=1, pady=1)
        
        exact_var = StringVar(value="True" if exact else "False")
        ttk.Combobox(self.table_frame, textvariable=exact_var, values=["True", "False"], width=8, state="readonly").grid(row=row, column=3, sticky="nsew", padx=1, pady=1)
        
        Button(self.table_frame, text="🗑", command=lambda r=row-1: self._delete_item(r), 
               bg="#e74c3c", fg="white", width=4).grid(row=row, column=4, sticky="nsew", padx=1, pady=1)
        
        self.items.append({
            "item_var": item_var,
            "res_var": res_var,
            "qty_var": qty_var,
            "exact_var": exact_var,
            "row": row
        })
    
    def _delete_item(self, index):
        if index < len(self.items):
            item = self.items.pop(index)
            for col in range(5):
                widget = self.table_frame.grid_slaves(row=item["row"], column=col)
                if widget:
                    widget[0].destroy()
            self._rebuild_table()
    
    def _rebuild_table(self):
        data = [(item["item_var"].get(), item["res_var"].get(), item["qty_var"].get(), item["exact_var"].get()) for item in self.items]
        for widget in self.table_frame.winfo_children():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()
        self.items = []
        for item_class, res_type, qty, exact in data:
            self._add_item(item_class, res_type, qty, exact == "True")
    
    def _clear_all(self):
        if messagebox.askyesno("Подтверждение", "Очистить все настройки крафта?"):
            for widget in self.table_frame.winfo_children():
                if int(widget.grid_info()["row"]) > 0:
                    widget.destroy()
            self.items = []
    
    def _do_save(self):
        """Сохранить в формате ConfigOverrideItemCraftingCosts"""
        # Группируем ресурсы по предмету
        items_dict = {}
        for item in self.items:
            item_class = item["item_var"].get().strip()
            if not item_class:
                continue
            
            if item_class not in items_dict:
                items_dict[item_class] = []
            
            try:
                qty = float(item["qty_var"].get())
            except:
                qty = 1.0
            
            items_dict[item_class].append({
                "type": item["res_var"].get().strip(),
                "qty": qty,
                "exact": item["exact_var"].get() == "True"
            })
        
        # Формируем конфигурацию
        config_lines = []
        for item_class, resources in items_dict.items():
            res_parts = []
            for res in resources:
                res_parts.append(f'(ResourceItemTypeString="{res["type"]}",BaseResourceRequirement={res["qty"]},bCraftingRequireExactResourceType={str(res["exact"]).lower()})')
            
            res_str = ",".join(res_parts)
            line = f'ConfigOverrideItemCraftingCosts=(ItemClassString="{item_class}",BaseCraftingResourceRequirements=({res_str}))'
            config_lines.append(line)
        
        # Сохраняем в Game.ini (аналогично стакам)
        content = self.ini_editor.game_ini.read_text(encoding='utf-8') if self.ini_editor.game_ini.exists() else ""
        lines = content.splitlines()
        new_lines = []
        skip = False
        
        for line in lines:
            if line.strip().startswith("ConfigOverrideItemCraftingCosts="):
                skip = True
            elif skip and line.strip().startswith("ConfigOverrideItemCraftingCosts="):
                skip = True
            else:
                skip = False
                new_lines.append(line)
        
        section_found = False
        output_lines = []
        for line in new_lines:
            output_lines.append(line)
            if line.strip().lower() == "[/script/shootergame.shootergamemode]":
                section_found = True
                output_lines.extend(config_lines)
        
        if not section_found and config_lines:
            output_lines.append("")
            output_lines.append("[/script/shootergame.shootergamemode]")
            output_lines.extend(config_lines)
        
        self.ini_editor.game_ini.write_text("\n".join(output_lines), encoding='utf-8')
    
    def _do_load(self):
        """Загрузка из Game.ini (упрощённая)"""
        pass
    
    def _populate_examples(self):
        """Примеры из запроса"""
        examples = [
            ("PrimalItemStructure_TekForge_Boss_C", "PrimalItemStructure_IndustrialForge_C", 64.0, False),
            ("PrimalItemStructure_TekForge_Boss_C", "PrimalItemTrophy_Dragon_Alpha_C", 5.0, False),
            ("PrimalItemStructure_TekForge_Boss_C", "PrimalItem_WeaponElectronicBinoculars_C", 1.0, False),
            ("PrimalItemStructure_TekForge_Boss_C", "PrimalItemResource_MetalIngot_C", 99999.0, False),
            ("PrimalItemStructure_FridgeTek_Boss_C", "PrimalItemStructure_IceBox_C", 64.0, False),
            ("PrimalItemStructure_FridgeTek_Boss_C", "PrimalItemTrophy_Dragon_Alpha_C", 1.0, False),
            ("PrimalItemStructure_FridgeTek_Boss_C", "PrimalItem_WeaponElectronicBinoculars_C", 1.0, False),
            ("PrimalItemStructure_FridgeTek_Boss_C", "PrimalItemResource_MetalIngot_C", 50000.0, False),
        ]
        
        for item_class, res_type, qty, exact in examples:
            self._add_item(item_class, res_type, qty, exact)