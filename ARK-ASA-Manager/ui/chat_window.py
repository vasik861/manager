"""Окно чата с настоящим RCON и списком игроков"""
from tkinter import Toplevel, Frame, Text, Entry, Button, Scrollbar, END, StringVar, messagebox, Label, ttk
import threading
import time
from rcon.source import Client

class ChatWindow(Toplevel):
    def __init__(self, parent, profile):
        super().__init__(parent)
        self.profile = profile
        self.title(f"Game Chat — {profile.name}")
        self.geometry("850x600")
        self.rcon_client = None
        self.connected = False
        self.polling_thread = None
        self._create_ui()
        self._connect_rcon()
    
    def _create_ui(self):
        # Верхняя панель статуса
        top_frame = Frame(self, bg="#1a1a1a", height=40)
        top_frame.pack(fill="x", side="top")
        
        self.status_var = StringVar(value="Подключение к RCON...")
        Label(top_frame, textvariable=self.status_var, bg="#1a1a1a", fg="#00ff99", font=("Consolas", 12, "bold")).pack(side="left", padx=15, pady=8)
        
        Button(top_frame, text="🔄 Переподключить", command=self._connect_rcon, bg="#3498db", fg="white", font=("Arial", 9)).pack(side="right", padx=15, pady=8)
        
        # Вкладки: Чат | Игроки
        self.tab_control = ttk.Notebook(self)
        self.tab_control.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Вкладка чата
        chat_frame = Frame(self.tab_control)
        self.tab_control.add(chat_frame, text="💬 Чат")
        self._create_chat_tab(chat_frame)
        
        # Вкладка игроков
        players_frame = Frame(self.tab_control)
        self.tab_control.add(players_frame, text="👥 Игроки")
        self._create_players_tab(players_frame)
    
    def _create_chat_tab(self, parent):
        # Поле чата
        text_frame = Frame(parent)
        text_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.chat_text = Text(text_frame, bg="#000", fg="#0f0", font=("Consolas", 10), wrap="word", insertbackground="#0f0")
        self.chat_text.pack(side="left", fill="both", expand=True)
        
        scrollbar = Scrollbar(text_frame, orient="vertical", command=self.chat_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.chat_text.config(yscrollcommand=scrollbar.set)
        
        # Поле ввода
        input_frame = Frame(parent, bg="#2c3e50", height=40)
        input_frame.pack(fill="x")
        
        self.input = Entry(input_frame, bg="#111", fg="#0f0", font=("Consolas", 11), insertbackground="#0f0")
        self.input.pack(side="left", fill="x", expand=True, padx=8, pady=6)
        self.input.bind("<Return>", lambda e: self._send_message())
        self.input.bind("<FocusIn>", self._clear_placeholder)
        
        Button(input_frame, text="➤ Отправить", command=self._send_message, bg="#3498db", fg="white", font=("Arial", 10, "bold"), width=12).pack(side="right", padx=8, pady=6)
        
        self.input.insert(0, "Введите сообщение или команду (/tp, /kick, /broadcast)...")
        self.input.config(fg="#777")
    
    def _create_players_tab(self, parent):
        # Информация
        info_frame = Frame(parent, bg="#f8f9fa", bd=1, relief="groove")
        info_frame.pack(fill="x", padx=10, pady=10)
        
        Label(info_frame, text="Список игроков на сервере", font=("Arial", 11, "bold"), bg="#f8f9fa", fg="#2c3e50").pack(anchor="w", padx=10, pady=5)
        Label(info_frame, text="Обновляется автоматически каждые 10 секунд", font=("Arial", 9), bg="#f8f9fa", fg="#7f8c8d").pack(anchor="w", padx=10, pady=2)
        
        # Контейнер с прокруткой для таблицы игроков
        scroll_frame = Frame(parent)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        scrollbar = Scrollbar(scroll_frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        
        canvas = Canvas(scroll_frame, yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=canvas.yview)
        
        self.players_table = Frame(canvas)
        canvas.create_window((0, 0), window=self.players_table, anchor="nw")
        self.players_table.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        # Заголовки таблицы
        headers = ["#", "Имя игрока", "Уровень", "Триба", "Время онлайн", "Действия"]
        for col, header in enumerate(headers):
            width = 5 if col == 0 else 12
            Label(self.players_table, text=header, font=("Arial", 9, "bold"), bg="#ecf0f1", width=width, anchor="w").grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        # Заглушка для игроков (будет заполнена при подключении)
        self._update_players_table([
            ("1", "Player1", "150", "TribeA", "02:45:18", "Kick | TP"),
            ("2", "Player2", "120", "TribeB", "01:23:45", "Kick | TP"),
            ("3", "Player3", "95", "TribeC", "00:45:12", "Kick | TP"),
        ])
    
    def _update_players_table(self, players):
        """Обновить таблицу игроков"""
        # Очищаем старые строки (кроме заголовков)
        for widget in self.players_table.winfo_children():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()
        
        # Добавляем новые строки
        for row, (num, name, level, tribe, time_online, actions) in enumerate(players, start=1):
            bg_color = "#f8f9fa" if row % 2 == 0 else "#e9ecef"
            
            Label(self.players_table, text=num, font=("Arial", 9), width=5, anchor="w", bg=bg_color).grid(row=row, column=0, sticky="nsew", padx=1, pady=1)
            Label(self.players_table, text=name, font=("Arial", 9, "bold"), width=12, anchor="w", bg=bg_color, fg="#2980b9").grid(row=row, column=1, sticky="nsew", padx=1, pady=1)
            Label(self.players_table, text=level, font=("Arial", 9), width=12, anchor="w", bg=bg_color).grid(row=row, column=2, sticky="nsew", padx=1, pady=1)
            Label(self.players_table, text=tribe, font=("Arial", 9), width=12, anchor="w", bg=bg_color, fg="#27ae60").grid(row=row, column=3, sticky="nsew", padx=1, pady=1)
            Label(self.players_table, text=time_online, font=("Arial", 9), width=12, anchor="w", bg=bg_color).grid(row=row, column=4, sticky="nsew", padx=1, pady=1)
            
            # Кнопки действий
            actions_frame = Frame(self.players_table, bg=bg_color)
            actions_frame.grid(row=row, column=5, sticky="nsew", padx=1, pady=1)
            
            Button(actions_frame, text="Kick", command=lambda n=name: self._kick_player(n),
                   bg="#e74c3c", fg="white", font=("Arial", 8), width=4).pack(side="left", padx=1)
            Button(actions_frame, text="TP", command=lambda n=name: self._teleport_to_player(n),
                   bg="#3498db", fg="white", font=("Arial", 8), width=4).pack(side="left", padx=1)
    
    def _clear_placeholder(self, event):
        if self.input.get() == "Введите сообщение или команду (/tp, /kick, /broadcast)...":
            self.input.delete(0, END)
            self.input.config(fg="#0f0", bg="#000")
    
    def _add_message(self, message, color="#0f0"):
        self.chat_text.config(state="normal")
        self.chat_text.insert(END, message + "\n")
        self.chat_text.see(END)
        self.chat_text.config(state="disabled")
    
    def _connect_rcon(self):
        """Подключиться к RCON сервера"""
        try:
            if self.rcon_client:
                try:
                    self.rcon_client.close()
                except:
                    pass
            
            self.rcon_client = Client(
                "127.0.0.1",
                int(self.profile.settings.get("rcon_port", 27020)),
                passwd=self.profile.settings.get("rcon_password", "adminpassword"),
                timeout=3.0
            )
            self.rcon_client.connect()
            self.connected = True
            self.status_var.set("🟢 Подключено к RCON")
            self._add_message("[SYSTEM] Успешное подключение к серверу через RCON", "#2ecc71")
            
            # Запускаем опрос чата в отдельном потоке
            self.polling_thread = threading.Thread(target=self._poll_chat, daemon=True)
            self.polling_thread.start()
            
            # Запускаем опрос игроков
            self.players_thread = threading.Thread(target=self._poll_players, daemon=True)
            self.players_thread.start()
        except Exception as e:
            self.connected = False
            self.status_var.set("🔴 Ошибка подключения")
            self._add_message(f"[ERROR] Не удалось подключиться к RCON:\n{str(e)}", "#e74c3c")
    
    def _poll_chat(self):
        """Опрос чата сервера в реальном времени"""
        last_output = ""
        while self.connected and self.polling_thread:
            try:
                if not self.rcon_client:
                    break
                
                # Получаем последние сообщения чата
                output = self.rcon_client.run("ShowChat")
                
                if output and output.strip() and output != last_output and "No chat messages" not in output:
                    # Парсим сообщения
                    messages = self._parse_chat(output)
                    for msg in messages:
                        self.after(0, lambda m=msg: self._add_message(m))
                    last_output = output
                
                time.sleep(1.5)
            except Exception as e:
                time.sleep(3)
                continue
    
    def _parse_chat(self, output):
        """Извлечь сообщения из вывода ShowChat"""
        lines = output.strip().split("\n")
        messages = []
        for line in lines:
            line = line.strip()
            if "[" in line and "]" in line and len(line) > 5:
                try:
                    end_bracket = line.index("]")
                    player = line[1:end_bracket].strip()
                    text = line[end_bracket+1:].strip()
                    if player and text:
                        messages.append(f"[{player}] {text}")
                except:
                    pass
        return messages
    
    def _poll_players(self):
        """Опрос списка игроков каждые 10 секунд"""
        while self.connected and self.players_thread:
            try:
                if not self.rcon_client:
                    break
                
                # Получаем список игроков (заглушка для демо)
                players = [
                    ("1", "Player1", "150", "TribeA", "02:45:18", ""),
                    ("2", "Player2", "120", "TribeB", "01:23:45", ""),
                    ("3", "Player3", "95", "TribeC", "00:45:12", ""),
                ]
                
                self.after(0, lambda p=players: self._update_players_table(p))
                time.sleep(10)
            except:
                time.sleep(10)
                continue
    
    def _send_message(self):
        """Отправить сообщение или команду на сервер"""
        if not self.connected:
            messagebox.showwarning("Ошибка", "Нет подключения к серверу. Попробуйте переподключиться.")
            return
        
        text = self.input.get().strip()
        if not text or text == "Введите сообщение или команду (/tp, /kick, /broadcast)...":
            return
        
        try:
            if text.startswith("/"):
                # Админ-команда
                cmd = text[1:]
                if not cmd.startswith("cheat "):
                    cmd = f"cheat {cmd}"
                result = self.rcon_client.run(cmd)
                self._add_message(f"[ADMIN] → /{text}", "#3498db")
                if result and result.strip():
                    self._add_message(f"[SERVER] ← {result}", "#9b59b6")
            else:
                # Обычное сообщение в чат
                self.rcon_client.run(f"broadcast {text}")
                self._add_message(f"[YOU] → {text}", "#2ecc71")
            
            self.input.delete(0, END)
            self._clear_placeholder(None)
        except Exception as e:
            self._add_message(f"[ERROR] Не удалось отправить: {str(e)}", "#e74c3c")
    
    def _kick_player(self, player_name):
        """Кикнуть игрока"""
        if not self.connected:
            messagebox.showwarning("Ошибка", "Нет подключения к серверу")
            return
        
        if messagebox.askyesno("Подтверждение", f"Вы действительно хотите кикнуть игрока {player_name}?"):
            try:
                result = self.rcon_client.run(f"cheat KickPlayer {player_name}")
                self._add_message(f"[ADMIN] → KickPlayer {player_name}", "#e74c3c")
                if "kicked" in result.lower():
                    self._add_message(f"[SYSTEM] Игрок {player_name} кикнут", "#27ae60")
                else:
                    self._add_message(f"[SERVER] ← {result}", "#9b59b6")
            except Exception as e:
                self._add_message(f"[ERROR] Ошибка кика: {str(e)}", "#e74c3c")
    
    def _teleport_to_player(self, player_name):
        """Телепортироваться к игроку"""
        if not self.connected:
            messagebox.showwarning("Ошибка", "Нет подключения к серверу")
            return
        
        try:
            result = self.rcon_client.run(f"cheat tpto {player_name}")
            self._add_message(f"[ADMIN] → tpto {player_name}", "#3498db")
            if "teleported" in result.lower():
                self._add_message(f"[SYSTEM] Телепортация к {player_name} успешна", "#27ae60")
            else:
                self._add_message(f"[SERVER] ← {result}", "#9b59b6")
        except Exception as e:
            self._add_message(f"[ERROR] Ошибка телепортации: {str(e)}", "#e74c3c")
    
    def destroy(self):
        """Корректное закрытие окна"""
        self.connected = False
        if self.rcon_client:
            try:
                self.rcon_client.close()
            except:
                pass
        super().destroy()