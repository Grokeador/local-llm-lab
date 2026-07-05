# Python sicuro — pattern corretti per i compiti comuni

## Eseguire comandi di sistema (ping, ipconfig, ecc.) — command injection
Usare SEMPRE `subprocess.run` con gli argomenti in LISTA e senza `shell=True`.
NON esiste un modulo/API web per il ping: si usa il comando di sistema via subprocess.
MAI: `os.system(f"ping {host}")` o `subprocess.run(cmd, shell=True)` su input utente.

```python
import subprocess, platform, re

def ping_host(host: str) -> str:
    if not re.fullmatch(r"[a-zA-Z0-9.\-]+", host):   # valida l'input
        raise ValueError("host non valido")
    flag = "-n" if platform.system() == "Windows" else "-c"
    r = subprocess.run(["ping", flag, "1", host], capture_output=True, text=True, timeout=10)
    return r.stdout
```

## Query SQL (sqlite3) — SQL injection
Placeholder `?`, mai f-string o concatenazione.

```python
cur.execute("SELECT * FROM users WHERE name = ?", (nome,))   # SÌ
# MAI: cur.execute(f"SELECT * FROM users WHERE name = '{nome}'")
```

## Segreti e chiavi API
Mai nel codice. Leggerli dall'ambiente:

```python
import os
api_key = os.environ["API_KEY"]   # KeyError se manca: meglio fallire che avere un default finto
```

## Hash delle password
Mai in chiaro, mai MD5/SHA1 semplici. Libreria standard:

```python
import hashlib, os
salt = os.urandom(16)
h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)
# salvare salt + h; per verificare: ricalcolare con lo stesso salt e confrontare con hmac.compare_digest
```

## Percorsi file da input utente — path traversal
L'utente non deve poter uscire dalla cartella base con `../`.

```python
from pathlib import Path
base = Path("uploads").resolve()
dest = (base / nome_file).resolve()
if not dest.is_relative_to(base):
    raise ValueError("percorso non consentito")
```

## Deserializzazione di dati non fidati
- MAI `pickle.loads()` su dati esterni (esegue codice arbitrario).
- Per YAML: `yaml.safe_load()`, mai `yaml.load()` senza Loader.
- Per dati esterni preferire JSON (`json.loads`), che non esegue codice.

## eval / exec
MAI `eval()` o `exec()` su input utente. Per convertire numeri: `int(x)`, `float(x)`.
Per espressioni letterali: `ast.literal_eval(x)` (accetta solo costanti, non codice).

## Richieste HTTP in uscita
Sempre con timeout e TLS verificato:

```python
import requests
r = requests.get(url, timeout=10)   # verify=True è il default: NON disattivarlo
```

## Errori e log
- In produzione: messaggi generici all'utente, dettagli solo nei log.
- MAI loggare password, token o chiavi.
