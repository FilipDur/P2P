import socket
import threading
import time
import json
import os

def mock_peer(port, balance):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('127.0.0.1', port))
    s.listen(1)
    while True:
        conn, addr = s.accept()
        data = conn.recv(1024).decode('utf-8').strip()
        if data == "BA":
            conn.send(f"BA {balance}\n".encode('utf-8'))
        elif data == "BN":
            conn.send(f"BN 1\n".encode('utf-8'))
        conn.close()

if __name__ == "__main__":
    threading.Thread(target=mock_peer, args=(65526, 1000), daemon=True).start()
    threading.Thread(target=mock_peer, args=(65527, 2000), daemon=True).start()
    
    print("Testovaci peery spusteny na 65526 (1000) a 65527 (2000)")
    time.sleep(1)
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect(('127.0.0.1', 65525))
            s.send("RP 1500\n".encode('utf-8'))
            resp = s.recv(1024).decode('utf-8')
            print(f"Odpoved ze serveru: {resp.strip()}")
            
            if "127.0.0.1 (2000)" in resp:
                print("TEST PROSEL: Prikaz RP spravne identifikoval a prioritizoval peery.")
            else:
                print("TEST SELHAL: Neocekavana odpoved.")
                
    except Exception as e:
        print(f"Pripojeni k hlavnimu serveru selhalo: {e}")
        print("Ujistete se, ze nejdriv bezi 'python main.py'!")
