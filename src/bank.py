import random
from src.storage import Storage


class Bank:
    def __init__(self, data_file):
        self.storage = Storage(data_file)

    def create_account(self):
        while True:
            acc_id = random.randint(10000, 99999)
            if acc_id not in self.storage.accounts:
                self.storage.accounts[acc_id] = 0
                self.storage.save()
                return acc_id

    def deposit(self, acc_id, amount):
        if acc_id in self.storage.accounts:
            self.storage.accounts[acc_id] += amount
            self.storage.save()
            return True
        return False

    def withdraw(self, acc_id, amount):
        if acc_id in self.storage.accounts:
            if self.storage.accounts[acc_id] >= amount:
                self.storage.accounts[acc_id] -= amount
                self.storage.save()
                return True
        return False

    def get_balance(self, acc_id):
        return self.storage.accounts.get(acc_id, None)

    def remove_account(self, acc_id):
        if acc_id in self.storage.accounts:
            if self.storage.accounts[acc_id] == 0:
                del self.storage.accounts[acc_id]
                self.storage.save()
                return True
        return False

    def get_total_amount(self):
        return sum(self.storage.accounts.values())

    def get_clients_count(self):
        return len(self.storage.accounts)