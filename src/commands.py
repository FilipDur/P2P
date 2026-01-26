from src.p2p_client import P2PClient

class CommandHandler:
    def __init__(self, bank, config):
        self.bank = bank
        self.my_ip = config["ip"]
        self.peers = config.get("peers", [])
        self.p2p = P2PClient(timeout=config.get("timeout", 5))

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

            elif cmd == "RP":
                if not args: return "ER Chybi cilova castka"
                target_amount = int(args[0])
                network_info = self.p2p.scan_peers(self.peers)
                
                # Seřadit peery podle částky sestupně
                network_info.sort(key=lambda x: x["amount"], reverse=True)
                
                reachable_amount = sum(n["amount"] for n in network_info)
                if reachable_amount < target_amount:
                    targets = ", ".join([f"{n['ip']} ({n['amount']})" for n in network_info])
                    return f"RP Cil {target_amount} nedosazitelny. Celkem v siti: {reachable_amount}. Peery: {targets}"
                
                chosen_peers = []
                current_sum = 0
                for n in network_info:
                    chosen_peers.append(f"{n['ip']} ({n['amount']})")
                    current_sum += n["amount"]
                    if current_sum >= target_amount:
                        break
                
                return f"RP Strategie: Vyloupit {', '.join(chosen_peers)}"

            if not args: return "ER Chybi argumenty"

            if "/" not in args[0]: return "ER Spatny format (ocekavano UCET/IP)"
            acc_str, ip = args[0].split("/")
            acc_id = int(acc_str)

            if ip != self.my_ip:
                target_peer = next((p for p in self.peers if p["ip"] == ip), None)
                if not target_peer:
                    target_port = 65525
                else:
                    target_port = target_peer.get("port", 65525)
                
                proxy_cmd = f"{cmd} {' '.join(args)}"
                return self.p2p.send_command(ip, target_port, proxy_cmd)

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
                return "ER Nelze smazat (nenulovy zustatek nebo neexistuje)"

            return "ER Neznamy prikaz"

        except ValueError:
            return "ER Chyba formatu cisla"
        except Exception as e:
            import traceback
            logging.error(traceback.format_exc())
            return f"ER Chyba serveru: {e}"
