import json
import os
import logging

class Storage:
    def __init__(self, filepath):
        self.filepath = filepath
        self.accounts = {}
        self._load()

    def _load(self):
        if not os.path.exists(self.filepath):
            self.accounts = {}
            return
        try:
            with open(self.filepath, 'r') as f:
                data = json.load(f)
                self.accounts = {int(k): v for k, v in data.items()}
            logging.info(f"Data nactena: {len(self.accounts)} uctu.")
        except Exception as e:
            logging.error(f"Chyba pri nacitani dat: {e}")
            self.accounts = {}

    def save(self):
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, 'w') as f:
            json.dump(self.accounts, f)