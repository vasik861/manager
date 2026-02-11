"""RCON клиент (заглушка для первого запуска)"""
class RconClient:
    """Заглушка — настоящий RCON подключим на следующем шаге"""
    def __init__(self, host: str, port: int, password: str):
        self.host = host
        self.port = port
        self.password = password
        self.connected = False
    
    def connect(self) -> tuple[bool, str]:
        # Заглушка — всегда успешна для демо
        self.connected = True
        return True, "RCON подключён (демо-режим)"
    
    def send_command(self, command: str) -> str:
        if not self.connected:
            self.connect()
        return f"[ДЕМО] Команда выполнена: {command}"