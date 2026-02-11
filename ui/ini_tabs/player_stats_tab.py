"""Калькулятор статистики игрока с правильными параметрами"""
from tkinter import Frame, Label, Entry, StringVar, Button, messagebox
from .base_tab import BaseIniTab

class PlayerStatsTab(BaseIniTab):
    def __init__(self, parent, profile, **kwargs):
        super().__init__(parent, profile, "Статистика игрока", **kwargs)
        self.multipliers = {}
        self._create_content()
        self._load_config()
    
    def _create_content(self):
        info_frame = Frame(self, bg="#f8f9fa", bd=1, relief="groove")
        info_frame.pack(fill="x", padx=10, pady=10)
        
        Label(info_frame, text="Статистика игрока", font=("Arial", 12, "bold"), bg="#f8f9fa").pack(anchor="w", padx=10, pady=5)
        Label(info_frame, text="Изменяет базовые характеристики игрока через множители. Это означает начальные характеристики нового созданного персонажа.", 
              font=("Arial", 9), wraplength=600, bg="#f8f9fa", justify="left").pack(anchor="w", padx=10, pady=5)
        
        table_frame = Frame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        headers = ["Attribute", "Default", "Output", "Multiplier"]
        for col, header in enumerate(headers):
            width = 15 if col in [0, 1, 2] else 10
            Label(table_frame, text=header, font=("Arial", 9, "bold"), bg="#ecf0f1", width=width).grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        attributes = [
            (0, "Health", "1.0", "100.0"),
            (1, "Stamina", "1.0", "100.0"),
            (2, "Torpidity", "1.0", "200.0 (you still become unconscious at 50 regardless of total amount)"),
            (3, "Oxygen", "1.0", "100.0"),
            (4, "Food", "1.0", "100.0"),
            (5, "Water", "1.0", "100.0"),
            (6, "Temperature", "0.0", "0.0 (Unused stat)"),
            (7, "Weight", "1.0", "100.0"),
            (8, "MeleeDamageMultiplier", "0.0", "100% (Base cannot be increased)"),
            (9, "SpeedMultiplier", "0.777", "100% (Base cannot be increased)"),
            (10, "TemperatureFortitude", "0.0", "0 (Base cannot be increased)"),
            (11, "CraftingSpeedMultiplier", "1.0", "100% (Base cannot be increased)")
        ]
        
        for row, (idx, name, default, output) in enumerate(attributes, start=1):
            Label(table_frame, text=f"{idx} {name}", font=("Arial", 9), width=15, anchor="w").grid(row=row, column=0, sticky="nsew", padx=1, pady=1)
            Label(table_frame, text=default, font=("Arial", 9), width=10, anchor="center").grid(row=row, column=1, sticky="nsew", padx=1, pady=1)
            Label(table_frame, text=output, font=("Arial", 9), width=25, anchor="w").grid(row=row, column=2, sticky="nsew", padx=1, pady=1)
            
            mult_var = StringVar(value="1.0")
            self.multipliers[idx] = mult_var
            Entry(table_frame, textvariable=mult_var, width=8, justify="center").grid(row=row, column=3, sticky="nsew", padx=1, pady=1)
        
        btn_frame = Frame(self)
        btn_frame.pack(fill="x", padx=10, pady=5)
        
        Button(btn_frame, text="✅ Сохранить в Game.ini", command=self._save_config, bg="#27ae60", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="🔄 Обновить", command=self._load_config, bg="#3498db", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="❓ Справка", command=self._show_help, bg="#f39c12", fg="white", font=("Arial", 9)).pack(side="right", padx=5)
    
    def _show_help(self):
        help_text = """Статистика игрока:

1. КАК РАБОТАЕТ?
   • Множитель умножается на базовое значение атрибута
   • Например: Health = 100 * 2.0 = 200 HP

2. ПРИМЕРЫ:
   • Health: 1.0 = 100 HP (стандартное значение)
   • Oxygen: 2.0 = 200 кислорода (вместо 100)
   • Torpidity: 0.5 = 100 точек (вместо 200)

3. ВАЖНЫЕ ЗАМЕЧАНИЯ:
   • Torpidity: 200 точек = 50 секунд оглушения
   • Temperature: 0.0 = отключена
   • MeleeDamageMultiplier: 0.0 = базовое значение (100%)
   • SpeedMultiplier: 0.777 = 100% (базовое значение)
   • TemperatureFortitude: 0.0 = отключена

4. РЕКОМЕНДАЦИИ:
   • Health: 1.0-1.5 (стандартные значения)
   • Oxygen: 2.0-3.0 (для дыхания под водой)
   • Torpidity: 0.5-1.0 (для сбалансированного оглушения)
   • Weight: 1.5-2.0 (для увеличения инвентаря)
"""
        messagebox.showinfo("Справка по статистике игрока", help_text)
    
    def _do_save(self):
        config_lines = []
        for idx in range(12):
            try:
                mult = float(self.multipliers[idx].get())
                config_lines.append(f"PlayerBaseStatMultipliers[{idx}]={mult}")
            except:
                continue
        
        content = self.ini_editor.gus_ini.read_text(encoding='utf-8') if self.ini_editor.gus_ini.exists() else ""
        lines = content.splitlines()
        new_lines = []
        in_server_settings = False
        
        for line in lines:
            if line.strip().lower() == "[serversettings]":
                in_server_settings = True
                new_lines.append(line)
                new_lines.extend(config_lines)
            elif in_server_settings and line.strip().startswith("PlayerBaseStatMultipliers["):
                continue
            else:
                new_lines.append(line)
                if in_server_settings and line.strip().startswith("[") and not line.strip().lower() == "[serversettings]":
                    in_server_settings = False
        
        if "[ServerSettings]" not in content and config_lines:
            new_lines.append("")
            new_lines.append("[ServerSettings]")
            new_lines.extend(config_lines)
        
        self.ini_editor.gus_ini.write_text("\n".join(new_lines), encoding='utf-8')
    
    def _do_load(self):
        if not self.ini_editor.gus_ini.exists():
            return
        
        content = self.ini_editor.gus_ini.read_text(encoding='utf-8')
        lines = content.splitlines()
        
        for line in lines:
            if line.strip().startswith("PlayerBaseStatMultipliers["):
                try:
                    start = line.find('[') + 1
                    end = line.find(']')
                    idx = int(line[start:end])
                    
                    start = line.find('=') + 1
                    value = float(line[start:])
                    
                    if idx in self.multipliers:
                        self.multipliers[idx].set(str(value))
                except:
                    continue