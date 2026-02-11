"""Калькулятор PerLevelStats"""
from tkinter import Frame, Label, Entry, StringVar, Button, messagebox
from tkinter import ttk
from .base_tab import BaseIniTab

class PerLevelStatsTab(BaseIniTab):
    def __init__(self, parent, profile, **kwargs):
        super().__init__(parent, profile, "PerLevelStats", **kwargs)
        self.stats = []
        self._create_content()
        self._load_config()
    
    def _create_content(self):
        info_frame = Frame(self, bg="#f8f9fa", bd=1, relief="groove")
        info_frame.pack(fill="x", padx=10, pady=10)
        
        Label(info_frame, text="PerLevelStats", font=("Arial", 12, "bold"), bg="#f8f9fa").pack(anchor="w", padx=10, pady=5)
        Label(info_frame, text="Множители характеристик за уровень для игроков и динозавров", 
              font=("Arial", 9), wraplength=600, bg="#f8f9fa", justify="left").pack(anchor="w", padx=10, pady=5)
        
        btn_frame = Frame(self)
        btn_frame.pack(fill="x", padx=10, pady=5)
        
        Button(btn_frame, text="➕ Добавить характеристику", command=self._add_stat, bg="#3498db", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        Button(btn_frame, text="📊 Примеры", command=self._populate_examples, bg="#2ecc71", fg="white", font=("Arial", 9)).pack(side="left", padx=5)
        
        table_frame = Frame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        headers = ["Stat Index", "Player Mult", "Wild Dino", "Tamed Dino", "Tamed Add", "Affinity Mult", "Действия"]
        for col, header in enumerate(headers):
            width = 10
            Label(table_frame, text=header, font=("Arial", 8, "bold"), bg="#ecf0f1", width=width).grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        self.table_frame = table_frame
    
    def _add_stat(self, index=0, player=1.0, wild=1.0, tamed=1.0, tamed_add=1.0, affinity=1.0):
        row = len(self.stats) + 1
        
        idx_var = StringVar(value=str(index))
        Entry(self.table_frame, textvariable=idx_var, width=8).grid(row=row, column=0, sticky="nsew", padx=1, pady=1)
        
        player_var = StringVar(value=str(player))
        Entry(self.table_frame, textvariable=player_var, width=8).grid(row=row, column=1, sticky="nsew", padx=1, pady=1)
        
        wild_var = StringVar(value=str(wild))
        Entry(self.table_frame, textvariable=wild_var, width=8).grid(row=row, column=2, sticky="nsew", padx=1, pady=1)
        
        tamed_var = StringVar(value=str(tamed))
        Entry(self.table_frame, textvariable=tamed_var, width=8).grid(row=row, column=3, sticky="nsew", padx=1, pady=1)
        
        tamed_add_var = StringVar(value=str(tamed_add))
        Entry(self.table_frame, textvariable=tamed_add_var, width=8).grid(row=row, column=4, sticky="nsew", padx=1, pady=1)
        
        affinity_var = StringVar(value=str(affinity))
        Entry(self.table_frame, textvariable=affinity_var, width=8).grid(row=row, column=5, sticky="nsew", padx=1, pady=1)
        
        Button(self.table_frame, text="🗑", command=lambda r=row-1: self._delete_stat(r), 
               bg="#e74c3c", fg="white", width=4).grid(row=row, column=6, sticky="nsew", padx=1, pady=1)
        
        self.stats.append({
            "idx_var": idx_var,
            "player_var": player_var,
            "wild_var": wild_var,
            "tamed_var": tamed_var,
            "tamed_add_var": tamed_add_var,
            "affinity_var": affinity_var,
            "row": row
        })
    
    def _delete_stat(self, index):
        if index < len(self.stats):
            item = self.stats.pop(index)
            for col in range(7):
                widget = self.table_frame.grid_slaves(row=item["row"], column=col)
                if widget:
                    widget[0].destroy()
            self._rebuild_table()
    
    def _rebuild_table(self):
        data = [(item["idx_var"].get(), item["player_var"].get(), item["wild_var"].get(), 
                item["tamed_var"].get(), item["tamed_add_var"].get(), item["affinity_var"].get()) 
                for item in self.stats]
        for widget in self.table_frame.winfo_children():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()
        self.stats = []
        for idx, p, w, t, ta, a in data:
            self._add_stat(idx, p, w, t, ta, a)
    
    def _populate_examples(self):
        """Примеры из запроса"""
        for widget in self.table_frame.winfo_children():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()
        self.stats = []
        
        examples = [
            (0, 1.5, 1.0, 1.0, 1.0, 1.0),
            (1, 1.5, 1.0, 1.0, 1.0, 1.0),
            (10, 2.0, 1.0, 1.0, 1.0, 1.0),
            (11, 1.5, 1.0, 1.0, 1.0, 1.0),
            (3, 1.5, 1.0, 1.0, 1.0, 1.0),
            (4, 1.5, 1.0, 1.0, 1.0, 1.0),
            (5, 1.5, 1.0, 1.0, 1.0, 1.0),
            (6, 1.5, 1.0, 1.0, 1.0, 1.0),
            (7, 3.0, 1.0, 1.0, 1.0, 1.0),
        ]
        
        for idx, player, wild, tamed, tamed_add, affinity in examples:
            self._add_stat(idx, player, wild, tamed, tamed_add, affinity)
    
    def _do_save(self):
        """Сохранить в формате PerLevelStatsMultiplier_Player[index]=value"""
        config_lines = []
        for stat in self.stats:
            try:
                idx = int(stat["idx_var"].get())
                player = float(stat["player_var"].get())
                config_lines.append(f"PerLevelStatsMultiplier_Player[{idx}]={player}")
            except:
                continue
        
        # Сохраняем в Game.ini -> [/script/shootergame.shootergamemode]
        content = self.ini_editor.game_ini.read_text(encoding='utf-8') if self.ini_editor.game_ini.exists() else ""
        lines = content.splitlines()
        new_lines = []
        in_section = False
        
        for line in lines:
            if line.strip().lower() == "[/script/shootergame.shootergamemode]":
                in_section = True
                new_lines.append(line)
                new_lines.extend(config_lines)
            elif in_section and line.strip().startswith("PerLevelStatsMultiplier_Player["):
                continue
            else:
                new_lines.append(line)
                if in_section and line.strip().startswith("[") and not line.strip().lower() == "[/script/shootergame.shootergamemode]":
                    in_section = False
        
        if "[/script/shootergame.shootergamemode]" not in content.lower() and config_lines:
            new_lines.append("")
            new_lines.append("[/script/shootergame.shootergamemode]")
            new_lines.extend(config_lines)
        
        self.ini_editor.game_ini.write_text("\n".join(new_lines), encoding='utf-8')
    
    def _do_load(self):
        """Загрузка из файла (упрощённая)"""
        pass