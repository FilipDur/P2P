import socket
import threading
import logging
from src.commands import CommandHandler


class TCPServer:
    def __init__(self, bank, config):
        self.host = "0.0.0.0"  # Poslouchat všude
        self.port = config["port"]
        self.timeout = config["timeout"]
        self.handler = CommandHandler(bank, config)
        self.running = True

    def start(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.bind((self.host, self.port))
            s.listen(5)
            logging.info(f"Server bezi na portu {self.port}")
            print(f"[*] Server bezi na portu {self.port}")

            while self.running:
                client, addr = s.accept()
                threading.Thread(target=self._handle_client, args=(client,)).start()
        except Exception as e:
            logging.error(f"Chyba serveru: {e}")

    def _handle_client(self, client):
        client.settimeout(self.timeout)
        try:
            req = client.recv(1024).decode('utf-8')
            if req:
                logging.info(f"Prijato: {req.strip()}")
                resp = self.handler.handle(req)
                logging.info(f"Odeslano: {resp}")
                client.send(f"{resp}\n".encode('utf-8'))
        except socket.timeout:
            logging.warning("Timeout klienta")
        except Exception as e:
            logging.error(f"Chyba spojeni: {e}")
        finally:
            client.close()