import socket
import logging

class P2PClient:
    def __init__(self, timeout=5):
        self.timeout = timeout

    def send_command(self, ip, port, command):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(self.timeout)
                s.connect((ip, port))
                s.send(f"{command}\n".encode('utf-8'))
                response = s.recv(1024).decode('utf-8').strip()
                return response
        except Exception as e:
            logging.error(f"Chyba P2P komunikace s {ip}:{port} - {e}")
            return f"ER Spojeni selhalo: {e}"

    def scan_peers(self, peers):
        results = []
        for peer in peers:
            ip = peer.get("ip")
            port = peer.get("port", 65525)
            
            ba_resp = self.send_command(ip, port, "BA")
            bn_resp = self.send_command(ip, port, "BN")
            
            if not ba_resp.startswith("ER") and not bn_resp.startswith("ER"):
                try:
                    amount = int(ba_resp.split()[1])
                    count = int(bn_resp.split()[1])
                    results.append({
                        "ip": ip,
                        "port": port,
                        "amount": amount,
                        "clients": count
                    })
                except (IndexError, ValueError):
                    continue
        return results
