class CommandHandler:
    def __init__(self, bank, config):
        self.bank = bank
        self.my_ip = config["ip"]

    def handle(self, raw_data):
        parts = raw_data.strip().split()
        if not parts: return "ER Prazdny prikaz"

        cmd = parts[0].upper()
        args = parts[1:]

        try:
            if cmd == "BC":
                return f"BC {self.my_ip}"

            elif cmd == "AC":
                new_id = self.bank.create_account()
                return f"AC {new_id}/{self.my_ip}"

            elif cmd == "BA":
                return f"BA {self.bank.get_total_amount()}"

            elif cmd == "BN":
                return f"BN {self.bank.get_clients_count()}"

            if not args: return "ER Chybi argumenty"

            if "/" not in args[0]: return "ER Spatny format (ocekavano UCET/IP)"
            acc_str, ip = args[0].split("/")
            acc_id = int(acc_str)

            if ip != self.my_ip:
                return "ER Proxy nepodporovano (Basic verze)"

            if cmd == "AD":
                if len(args) < 2: return "ER Chybi castka"
                if self.bank.deposit(acc_id, int(args[1])):
                    return "AD"
                return "ER Chyba vkladu"

            elif cmd == "AW":
                if len(args) < 2: return "ER Chybi castka"
                if self.bank.withdraw(acc_id, int(args[1])):
                    return "AW"
                return "ER Nedostatek penez"

            elif cmd == "AB":
                bal = self.bank.get_balance(acc_id)
                if bal is not None:
                    return f"AB {bal}"
                return "ER Ucet neexistuje"

            elif cmd == "AR":
                if self.bank.remove_account(acc_id):
                    return "AR"
                return "ER Nelze smazat"

            return "ER Neznamy prikaz"

        except ValueError:
            return "ER Chyba formatu cisla"
        except Exception as e:
            return f"ER Server error: {e}"