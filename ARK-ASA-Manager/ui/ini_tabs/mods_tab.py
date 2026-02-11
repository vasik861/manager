"""Редактор модов с адаптивной таблицей"""
from tkinter import Frame, Label, Button, messagebox, StringVar, Checkbutton, Entry
from tkinter import Scrollbar, Canvas, Toplevel
import webbrowser
from .base_tab import BaseIniTab

class ModsTab(BaseIniTab):
    def __init__(self, parent, profile, **kwargs):
        super().__init__(parent, profile, "Моды", **kwargs)
        self.row_frames = []
        self.check_vars = []
        self._create_content()
        self._load_config()
    
    def _create_content(self):
        # Верхняя панель
        top_frame = Frame(self, bg="#f8f9fa", height=60)
        top_frame.pack(fill="x", side="top", pady=5)
        
        Button(
            top_frame,
            text="✅ Сохранить",
            command=self._save_config,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            height=2
        ).pack(side="left", padx=15)
        
        Label(
            top_frame,
            textvariable=self.status_var,
            font=("Consolas", 10),
            bg="#f8f9fa",
            fg="#2c3e50"
        ).pack(side="right", padx=25)
        
        # Таблица модов
        table_frame = Frame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Заголовки таблицы
        headers = ["Enable", "Passive", "Mod Name", "Mod ID", "Download URL"]
        for col, header in enumerate(headers):
            width = 8 if col in [0, 1] else 20
            Label(table_frame, text=header, font=("Arial", 9, "bold"), bg="#ecf0f1", width=width, anchor="w").grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        # Контейнер с прокруткой
        scroll_frame = Frame(table_frame)
        scroll_frame.grid(row=1, column=0, columnspan=len(headers), sticky="nsew")
        
        scrollbar = Scrollbar(scroll_frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        
        canvas = Canvas(scroll_frame, yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=canvas.yview)
        
        self.inner_table = Frame(canvas)
        canvas.create_window((0, 0), window=self.inner_table, anchor="nw")
        self.inner_table.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        # Примеры данных
        examples = [
            ("✔️", "☐", "WBU12", "931119", ""),
            ("✔️", "☐", "Easy Transferable Element", "994715", ""),
            ("✔️", "☐", "Cliffans Backpacks", "938178", ""),
            ("✔️", "☐", "Super Cryo Storage", "933899", "https://curseforge.com/ark-survival-ascended/mods/super-cryo-storage"),
            ("☐", "☐", "Crybers Structures QoL+ (Crossplay)", "949075", "https://curseforge.com/ark-survival-ascended/mods/crybers-structures"),
            ("✔️", "☐", "ASA Api Utils", "955333", "https://curseforge.com/ark-survival-ascended/mods/asa-api-utils"),
            ("☐", "☐", "Love Ascended", "927084", "https://curseforge.com/ark-survival-ascended/mods/love-evolved"),
            ("☐", "☐", "Fear Ascended", "877752", "https://curseforge.com/ark-survival-ascended/mods/fear-ascended"),
            ("☐", "☐", "Winter Wonderland", "927090", "https://curseforge.com/ark-survival-ascended/mods/winter-wonderland"),
            ("☐", "☐", "Eggcellent Adventure", "877745", "https://curseforge.com/ark-survival-ascended/mods/eggcellentadventure"),
            ("✔️", "☐", "Awesome Teleporters!", "950914", "https://curseforge.com/ark-survival-ascended/mods/awesome-teleporters"),
            ("✔️", "☐", "QoL+", "939228", "https://curseforge.com/ark-survival-ascended/mods/qol"),
            ("✔️", "☐", "Awesome Spyglass!", "947033", "https://curseforge.com/ark-survival-ascended/mods/awesome-spyglass"),
            ("✔️", "☐", "Speed_Costumes CrossPlay", "932759", "https://curseforge.com/ark-survival-ascended/mods/speed_costumes")
        ]
        
        for row, data in enumerate(examples):
            self._add_mod_row(row, data)
        
        # Добавление модов
        add_frame = Frame(self, bg="#f8f9fa", bd=1, relief="groove")
        add_frame.pack(fill="x", padx=10, pady=10)
        
        Label(add_frame, text="Добавить мод: ModName,ModID,URL", font=("Arial", 10, "bold"), bg="#f8f9fa").pack(anchor="w", padx=10, pady=5)
        
        input_frame = Frame(add_frame, bg="#f8f9fa")
        input_frame.pack(fill="x", padx=10, pady=5)
        
        self.mod_entry = StringVar(value="")
        Entry(input_frame, textvariable=self.mod_entry, font=("Consolas", 10), width=60).pack(side="left", fill="x", expand=True)
        Button(input_frame, text="➕ Добавить", command=self._add_mod, bg="#3498db", fg="white", font=("Arial", 9)).pack(side="right", padx=5)
    
    def _add_mod_row(self, row, data):
        """Добавить строку с модом"""
        row_frame = Frame(self.inner_table)
        row_frame.pack(fill="x", pady=2, padx=5)
        self.row_frames.append(row_frame)
        
        # Enable
        enable_var = StringVar(value=data[0])
        self.check_vars.append(enable_var)
        Checkbutton(row_frame, variable=enable_var, onvalue="✔️", offvalue="☐", width=3).pack(side="left", padx=2)
        
        # Passive
        passive_var = StringVar(value=data[1])
        self.check_vars.append(passive_var)
        Checkbutton(row_frame, variable=passive_var, onvalue="✔️", offvalue="☐", width=3).pack(side="left", padx=2)
        
        # Mod Name
        mod_name = Label(row_frame, text=data[2], font=("Arial", 9), width=20, anchor="w")
        mod_name.pack(side="left", padx=5)
        
        # Mod ID
        mod_id = Label(row_frame, text=data[3], font=("Arial", 9), width=12, anchor="w")
        mod_id.pack(side="left", padx=5)
        
        # Download URL (кликабельный)
        url_text = data[4] if data[4] else "—"
        url_label = Label(row_frame, text=url_text, font=("Arial", 9, "underline"), fg="#3498db", width=30, anchor="w", cursor="hand2")
        url_label.pack(side="left", padx=5)
        if data[4]:
            url_label.bind("<Button-1>", lambda e, url=data[4]: self._open_url(url))
        
        # Кнопка удаления
        Button(row_frame, text="🗑", command=lambda r=row: self._delete_mod_row(r),
               bg="#e74c3c", fg="white", width=3, font=("Arial", 8)).pack(side="right", padx=5)
        
        # Чередование цветов для лучшей читаемости
        if row % 2 == 0:
            row_frame.configure(bg="#f8f9fa")
            mod_name.configure(bg="#f8f9fa")
            mod_id.configure(bg="#f8f9fa")
            url_label.configure(bg="#f8f9fa")
        else:
            row_frame.configure(bg="#e9ecef")
            mod_name.configure(bg="#e9ecef")
            mod_id.configure(bg="#e9ecef")
            url_label.configure(bg="#e9ecef")
    
    def _open_url(self, url):
        """Открыть URL в браузере"""
        try:
            webbrowser.open_new_tab(url)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть URL:\n{str(e)}")
    
    def _delete_mod_row(self, row):
        """Удалить строку из таблицы"""
        if row < len(self.row_frames):
            self.row_frames[row].destroy()
            del self.row_frames[row]
            self.status_var.set(f"Удалена строка {row}")
    
    def _add_mod(self):
        """Добавить мод вручную"""
        mod_data = self.mod_entry.get().strip()
        if not mod_data:
            messagebox.showerror("Ошибка", "Введите данные мода в формате: ModName,ModID,URL")
            return
        
        try:
            parts = mod_data.split(',')
            if len(parts) < 2:
                raise ValueError("Некорректный формат: требуется как минимум ModName и ModID")
            
            mod_name = parts[0].strip()
            mod_id = parts[1].strip()
            url = parts[2].strip() if len(parts) > 2 else ""
            
            if not mod_name or not mod_id:
                raise ValueError("ModName и ModID не могут быть пустыми")
            
            if not mod_id.isdigit():
                raise ValueError("Mod ID должен состоять только из цифр")
            
            # Добавляем новую строку
            row = len(self.row_frames)
            self._add_mod_row(row, ("✔️", "☐", mod_name, mod_id, url))
            
            self.mod_entry.set("")
            self.status_var.set(f"Добавлен мод: {mod_name}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Некорректный формат данных:\n{str(e)}")
    
    def _do_save(self):
        """Сохранить настройки модов"""
        active_mods = []
        for i in range(len(self.row_frames)):
            enable_var = getattr(self, f"cb_{i}_0", None)
            if enable_var and enable_var.get() == "✔️":
                mod_id_var = getattr(self, f"mod_{i}_3", None)
                if mod_id_var:
                    active_mods.append(mod_id_var.get())
        
        if active_mods:
            mods_str = ",".join(active_mods)
            launch_params = self.profile.settings.get("launch_params", "")
            if "-mod=" in launch_params:
                launch_params = launch_params.split("-mod=")[0].strip()
            launch_params = f"{launch_params} -mod={mods_str}".strip()
            self.profile.settings["launch_params"] = launch_params
            self.profile.save()
            self.status_var.set(f"Сохранено: {len(active_mods)} модов")
            messagebox.showinfo("Успех", f"Моды сохранены в параметрах запуска:\n-mod={mods_str}")
        else:
            self.status_var.set("Сохранено: 0 модов")
            messagebox.showinfo("Информация", "Моды не активированы. Нажмите на флажки для активации.")
    
    def _do_load(self):
        """Загрузить настройки модов"""
        launch_params = self.profile.settings.get("launch_params", "")
        mod_ids = []
        if "-mod=" in launch_params:
            mod_part = launch_params.split("-mod=")[1].strip().split()[0]
            mod_ids = [x.strip() for x in mod_part.split(",") if x.strip().isdigit()]
        
        self.status_var.set(f"Загружено: {len(mod_ids)} модов из параметров запуска")