# 🏦 Architektura P2P Bankovního Systému

> **Verze:** 1.0  
> **Poslední aktualizace:** Leden 2026  
> **Autor:** P2P Banking Team

---

## 📋 Obsah

1. [Přehled Systému](#-přehled-systému)
2. [Síťová Topologie](#-síťová-topologie)
3. [Architektura Nodu](#-architektura-nodu)
4. [Tok Dat](#-tok-dat)
5. [Komunikační Protokoly](#-komunikační-protokoly)
6. [Životní Cyklus Účtu](#-životní-cyklus-účtu)
7. [Přehled Příkazů](#-přehled-příkazů)

---

## 🌐 Přehled Systému

Tento P2P bankovní systém umožňuje decentralizované bankovní operace mezi více nezávislými bankovními nody. Každý node funguje jako samostatná banka, ale může komunikovat s ostatními nody pro cross-bank operace.

### Klíčové vlastnosti

| Vlastnost | Popis |
|-----------|-------|
| 🔄 **Decentralizace** | Žádný centrální server, každý node je nezávislý |
| 🔀 **Proxy Funkcionalita** | Nody mohou přeposílat požadavky jiným bankám |
| 🔍 **Robbery Plan** | Inteligentní skenování sítě pro analýzu bank |
| 💾 **Perzistence** | Automatické ukládání dat do JSON souborů |

---

## 🌍 Síťová Topologie

Vizualizace propojení více bankovních nodů v P2P síti:

```mermaid
graph TB
    subgraph "🌐 P2P Bankovní Síť"
        subgraph "Node A - 10.0.0.1:65525"
            A_SERVER[🖥️ TCP Server]
            A_BANK[(🏦 Databáze)]
            A_SERVER --> A_BANK
        end
        
        subgraph "Node B - 10.0.0.2:65525"
            B_SERVER[🖥️ TCP Server]
            B_BANK[(🏦 Databáze)]
            B_SERVER --> B_BANK
        end
        
        subgraph "Node C - 10.0.0.3:65525"
            C_SERVER[🖥️ TCP Server]
            C_BANK[(🏦 Databáze)]
            C_SERVER --> C_BANK
        end
    end
    
    CLIENT1[👤 Klient 1]
    CLIENT2[👤 Klient 2]
    
    CLIENT1 -.->|TCP| A_SERVER
    CLIENT2 -.->|TCP| B_SERVER
    
    A_SERVER <--->|P2P Protokol| B_SERVER
    B_SERVER <--->|P2P Protokol| C_SERVER
    A_SERVER <--->|P2P Protokol| C_SERVER
    
    style A_SERVER fill:#4CAF50,stroke:#2E7D32,color:#fff
    style B_SERVER fill:#2196F3,stroke:#1565C0,color:#fff
    style C_SERVER fill:#FF9800,stroke:#EF6C00,color:#fff
    style A_BANK fill:#E8F5E9,stroke:#4CAF50
    style B_BANK fill:#E3F2FD,stroke:#2196F3
    style C_BANK fill:#FFF3E0,stroke:#FF9800
```

---

## 🏗️ Architektura Nodu

### Diagram komponent

Každý bankovní node se skládá z následujících komponent:

```mermaid
graph LR
    subgraph "📦 Bankovní Node"
        direction TB
        
        subgraph "🔌 Vstupní vrstva"
            TCP[TCP Server<br/>Port 65525]
            PARSER[Parser Příkazů]
        end
        
        subgraph "⚙️ Business vrstva"
            HANDLER[Obsluha Příkazů]
            BANK[Bankovní Služba]
            P2P[P2P Klient]
        end
        
        subgraph "💾 Datová vrstva"
            STORAGE[(Úložiště<br/>JSON)]
            LOGGER[📝 Logger]
        end
    end
    
    CLIENT[👤 Klient] -->|Příkaz| TCP
    TCP --> PARSER
    PARSER --> HANDLER
    HANDLER --> BANK
    HANDLER -->|Proxy| P2P
    BANK --> STORAGE
    HANDLER --> LOGGER
    P2P -->|TCP| OTHER[🌐 Ostatní Nody]
    
    style TCP fill:#673AB7,stroke:#4527A0,color:#fff
    style HANDLER fill:#009688,stroke:#00695C,color:#fff
    style BANK fill:#3F51B5,stroke:#283593,color:#fff
    style STORAGE fill:#FF5722,stroke:#D84315,color:#fff
```

### Class Diagram

Detailní pohled na třídy a jejich vztahy:

```mermaid
classDiagram
    class Aplikace {
        +start(port)
        +stop()
    }

    class TCPServer {
        -host: str
        -port: int
        +listen(port)
        +handleConnection(socket)
        +shutdown()
    }

    class ParserPrikazu {
        +parse(rawString) : Prikaz
        +validate(Prikaz) : bool
    }

    class ObsluhaPrikazu {
        -bankovniSluzba: BankovniSluzba
        -p2pKlient: P2PKlient
        +execute(Prikaz) : Odpoved
    }

    class BankovniSluzba {
        -uloziste: Uloziste
        +vytvorUcet() int
        +vlozit(idUctu, castka)
        +vybrat(idUctu, castka)
        +ziskatZustatek(idUctu) int
        +smazatUcet(idUctu) bool
        +ziskatCelkovyZustatek() int
        +ziskatPocetKlientu() int
    }

    class Uloziste {
        -ucty: Map~int, int~
        -cesta: str
        +ulozit()
        +nacist()
        +existujeUcet(id) bool
    }

    class P2PKlient {
        +poslatPrikaz(ip, prikaz) Odpoved
        +skenujSit(peery) List
    }

    Aplikace --> TCPServer
    TCPServer --> ParserPrikazu
    TCPServer --> ObsluhaPrikazu
    ObsluhaPrikazu --> BankovniSluzba
    ObsluhaPrikazu --> P2PKlient
    BankovniSluzba --> Uloziste
```

---

## 🔄 Tok Dat

### Lokální operace

```mermaid
sequenceDiagram
    autonumber
    actor Klient as 👤 Klient
    participant Server as 🖥️ TCP Server
    participant Parser as 📋 Parser
    participant Handler as ⚙️ Handler
    participant Bank as 🏦 Banka
    participant Storage as 💾 Úložiště
    
    Klient->>+Server: AC (Vytvořit účet)
    Server->>+Parser: Parsovat příkaz
    Parser-->>-Server: Prikaz(typ=AC)
    Server->>+Handler: Zpracovat příkaz
    Handler->>+Bank: vytvorUcet()
    Bank->>+Storage: Uložit nový účet
    Storage-->>-Bank: OK
    Bank-->>-Handler: accountId=10001
    Handler-->>-Server: AC 10001/10.0.0.1
    Server-->>-Klient: AC 10001/10.0.0.1
    
    Note over Klient,Storage: ✅ Účet úspěšně vytvořen
```

### Proxy operace (Cross-Bank)

Když klient posílá příkaz určený pro jinou banku:

```mermaid
sequenceDiagram
    autonumber
    actor Klient as 👤 Klient
    participant NodeA as 🏦 Node A<br/>(10.0.0.1)
    participant NodeB as 🏦 Node B<br/>(10.0.0.2)
    
    rect rgb(230, 245, 255)
        Note over Klient,NodeB: 💰 Vklad na účet v jiné bance
        Klient->>+NodeA: AD 10001/10.0.0.2 5000
        
        NodeA->>NodeA: 🔍 Kontrola IP
        Note right of NodeA: IP 10.0.0.2 ≠ lokální
        
        NodeA->>+NodeB: AD 10001/10.0.0.2 5000
        NodeB->>NodeB: ✓ Ověřit účet
        NodeB->>NodeB: 💵 Aktualizovat zůstatek
        NodeB-->>-NodeA: AD
        
        NodeA-->>-Klient: AD
    end
    
    Note over Klient,NodeB: ✅ Vklad úspěšný přes proxy
```

### Robbery Plan (RP) - Skenování sítě

```mermaid
sequenceDiagram
    autonumber
    actor Hacker as 🎭 Hacker
    participant MujNode as 🏦 Můj Node
    participant Peer1 as 🏦 Peer 1
    participant Peer2 as 🏦 Peer 2
    participant Peer3 as 🏦 Peer 3
    
    Hacker->>+MujNode: RP 1000000
    Note over MujNode: 🔍 Zahájit skenování
    
    par Paralelní skenování
        rect rgb(255, 245, 230)
            MujNode->>+Peer1: BA
            Peer1-->>-MujNode: BA 300000
            MujNode->>+Peer1: BN
            Peer1-->>-MujNode: BN 15
        end
    and
        rect rgb(230, 255, 230)
            MujNode->>+Peer2: BA
            Peer2-->>-MujNode: BA 800000
            MujNode->>+Peer2: BN
            Peer2-->>-MujNode: BN 3
        end
    and
        rect rgb(245, 230, 255)
            MujNode->>+Peer3: BA
            Peer3-->>-MujNode: BA 500000
            MujNode->>+Peer3: BN
            Peer3-->>-MujNode: BN 8
        end
    end
    
    Note over MujNode: 🧮 Vypočítat optimální strategii
    Note over MujNode: Strategie: Peer2 (800k) + Peer3 (500k) = 1.3M
    
    MujNode-->>-Hacker: RP Vyloupit Peer2, Peer3...
```

---

## ♻️ Životní Cyklus Účtu

```mermaid
stateDiagram-v2
    [*] --> Neexistuje: Inicializace
    
    Neexistuje --> Aktivni: AC ✨
    note right of Aktivni: Účet je připraven<br/>k transakcím
    
    Aktivni --> Aktivni: AD 💰 (Vklad)
    Aktivni --> Aktivni: AW 💸 (Výběr)
    Aktivni --> Aktivni: AB 📊 (Kontrola)
    
    Aktivni --> Smazan: AR ❌<br/>[zůstatek = 0]
    Aktivni --> ChybaSmazani: AR ⚠️<br/>[zůstatek > 0]
    
    ChybaSmazani --> Aktivni: Vráceno
    Smazan --> [*]
    
    note right of ChybaSmazani: Nelze smazat účet<br/>s nenulovým zůstatkem
```

---

## 📡 Přehled Příkazů

### Příkazy a jejich flow

```mermaid
flowchart LR
    subgraph "📥 Vstup"
        CMD[Příkaz]
    end
    
    subgraph "🔀 Typy příkazů"
        direction TB
        BC[BC - Bank Code]
        AC[AC - Account Create]
        AD[AD - Account Deposit]
        AW[AW - Account Withdrawal]
        AB[AB - Account Balance]
        AR[AR - Account Remove]
        BA[BA - Bank Amount]
        BN[BN - Bank Number]
        RP[RP - Robbery Plan]
    end
    
    subgraph "📤 Výstup"
        OK[✅ Úspěch]
        ERR[❌ Chyba]
    end
    
    CMD --> BC & AC & AD & AW & AB & AR & BA & BN & RP
    BC & AC & AD & AW & AB & AR & BA & BN & RP --> OK
    BC & AC & AD & AW & AB & AR & BA & BN & RP --> ERR
    
    style OK fill:#4CAF50,color:#fff
    style ERR fill:#f44336,color:#fff
```

### Tabulka příkazů

| Emoji | Příkaz | Kód | Formát volání | Úspěšná odpověď | Chybová odpověď |
|:-----:|--------|:---:|---------------|-----------------|-----------------|
| 🏦 | Bank code | `BC` | `BC` | `BC <ip>` | `ER <zpráva>` |
| ➕ | Account create | `AC` | `AC` | `AC <účet>/<ip>` | `ER <zpráva>` |
| 💰 | Account deposit | `AD` | `AD <účet>/<ip> <částka>` | `AD` | `ER <zpráva>` |
| 💸 | Account withdrawal | `AW` | `AW <účet>/<ip> <částka>` | `AW` | `ER <zpráva>` |
| 📊 | Account balance | `AB` | `AB <účet>/<ip>` | `AB <částka>` | `ER <zpráva>` |
| ❌ | Account remove | `AR` | `AR <účet>/<ip>` | `AR` | `ER <zpráva>` |
| 💵 | Bank amount | `BA` | `BA` | `BA <částka>` | `ER <zpráva>` |
| 👥 | Bank number | `BN` | `BN` | `BN <počet>` | `ER <zpráva>` |
| 🎯 | Robbery plan | `RP` | `RP <částka>` | `RP <zpráva>` | `ER <zpráva>` |

---

## 🔧 Technické detaily

### Konfigurace (config.json)

```json
{
    "ip": "127.0.0.1",
    "port": 65525,
    "peers": [
        {"ip": "10.0.0.2", "port": 65525},
        {"ip": "10.0.0.3", "port": 65525}
    ]
}
```

### Datový model

```mermaid
erDiagram
    BANK ||--o{ ACCOUNT : contains
    BANK {
        string ip PK
        int port
        int total_balance
        int client_count
    }
    ACCOUNT {
        int id PK
        int balance
        string bank_ip FK
    }
```

---

## 📁 Struktura projektu

```
P2P/
├── 📄 main.py              # Vstupní bod aplikace
├── 📄 config.json          # Konfigurace nodu
├── 📁 src/
│   ├── 📄 server.py        # TCP server
│   ├── 📄 commands.py      # Obsluha příkazů
│   ├── 📄 bank.py          # Bankovní logika
│   ├── 📄 storage.py       # Perzistence dat
│   ├── 📄 p2p_client.py    # P2P komunikace
│   └── 📄 utils.py         # Pomocné funkce
├── 📁 data/
│   └── 📄 accounts.json    # Uložené účty
└── 📁 logs/
    └── 📄 bank.log         # Logy aplikace
```

---

<div align="center">

**🏦 P2P Banking System** | Built with ❤️ using Python

</div>
