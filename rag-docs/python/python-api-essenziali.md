# Python — API vere della libreria standard per i compiti comuni

Scheda anti-invenzione: queste sono le API REALI. Se un compito non è coperto qui,
dichiarare l'incertezza invece di inventare moduli o servizi web inesistenti.

## JSON — modulo `json`
```python
import json
dati = json.loads(testo)                    # stringa → oggetto Python
testo = json.dumps(dati, ensure_ascii=False, indent=2)   # oggetto → stringa
with open("f.json", encoding="utf-8") as f: # file → oggetto
    dati = json.load(f)
with open("f.json", "w", encoding="utf-8") as f:
    json.dump(dati, f, ensure_ascii=False, indent=2)
```
Errore da gestire: `json.JSONDecodeError` (input malformato).

## File e percorsi — `pathlib`
```python
from pathlib import Path
p = Path("cartella") / "file.txt"
testo = p.read_text(encoding="utf-8")
p.write_text("ciao", encoding="utf-8")
p.exists(); p.is_file(); p.mkdir(parents=True, exist_ok=True)
for f in Path(".").glob("*.py"): ...
```

## Comandi di sistema — `subprocess` (NON esistono API web per ping/ipconfig)
```python
import subprocess
r = subprocess.run(["comando", "arg1"], capture_output=True, text=True, timeout=10)
r.stdout, r.stderr, r.returncode
```
Argomenti sempre in lista; niente `shell=True` su input utente.

## Database — `sqlite3`
```python
import sqlite3
conn = sqlite3.connect("db.sqlite")
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT)")
cur.execute("INSERT INTO users (name) VALUES (?)", (nome,))
conn.commit()
riga = cur.execute("SELECT * FROM users WHERE name = ?", (nome,)).fetchone()  # tupla o None
righe = cur.execute("SELECT * FROM users").fetchall()                          # lista di tuple
conn.close()
```
Nota: `fetchone()` restituisce una TUPLA (o None), non un dizionario.

## HTTP — `urllib.request` (standard) o `requests` (esterna)
```python
# standard, senza installare nulla:
from urllib.request import urlopen
import json
with urlopen("https://api.example.com/data", timeout=10) as r:
    dati = json.loads(r.read().decode("utf-8"))

# con requests (pip install requests):
import requests
r = requests.get(url, timeout=10)
dati = r.json()
```

## Date e ore — `datetime`
```python
from datetime import datetime, timedelta
ora = datetime.now()
testo = ora.strftime("%d/%m/%Y %H:%M")
dt = datetime.strptime("05/07/2026", "%d/%m/%Y")
domani = ora + timedelta(days=1)
```

## CSV — modulo `csv`
```python
import csv
with open("f.csv", newline="", encoding="utf-8") as f:
    for riga in csv.DictReader(f): ...      # riga = dict per intestazione
with open("out.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["a", "b"])
```

## Variabili d'ambiente — `os`
```python
import os
valore = os.environ.get("NOME_VAR")         # None se assente
obbligatoria = os.environ["API_KEY"]        # KeyError se assente
```

## Ambienti virtuali e pacchetti
```
python -m venv .venv
.venv\Scripts\activate        (Windows)  |  source .venv/bin/activate  (Linux/Mac)
pip install nome-pacchetto
```
