# Mini-benchmark didattico: misura pass@1 del modello locale eseguendo il codice.
import json, re, urllib.request

# Ogni problema: prompt + nome funzione + test "nascosti" (assert).
PROBLEMI = [
    ("Scrivi una funzione Python `def somma(a, b):` che restituisce la somma di a e b.",
     ["assert somma(2,3)==5", "assert somma(-1,1)==0"]),
    ("Scrivi una funzione Python `def e_pari(n):` che restituisce True se n e' pari, False altrimenti.",
     ["assert e_pari(4)==True", "assert e_pari(7)==False"]),
    ("Scrivi una funzione Python `def inverti(s):` che restituisce la stringa s al contrario.",
     ["assert inverti('ciao')=='oaic'", "assert inverti('')==''"]),
    ("Scrivi una funzione Python `def fattoriale(n):` che restituisce n! (5->120, 0->1).",
     ["assert fattoriale(5)==120", "assert fattoriale(0)==1"]),
]

def chiedi(prompt):
    body = json.dumps({"model": "qwen-coder", "prompt": prompt, "stream": False,
                       "options": {"temperature": 0}}).encode()  # temp 0 = riproducibile
    req = urllib.request.Request("http://localhost:11434/api/generate", body,
                                 {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))["response"]

def estrai_codice(testo):
    m = re.search(r"```(?:python)?\s*(.*?)```", testo, re.DOTALL)
    return m.group(1) if m else testo

passati = 0
for i, (prompt, test) in enumerate(PROBLEMI, 1):
    codice = estrai_codice(chiedi(prompt))
    ns = {}
    ok = True
    try:
        exec(codice, ns)              # 1) definisce la funzione scritta dal modello
        for t in test:
            exec(t, ns)               # 2) esegue gli assert: se uno fallisce -> eccezione
    except Exception as e:
        ok = False
        errore = type(e).__name__
    if ok:
        passati += 1
        print(f"  Problema {i}: PASS")
    else:
        print(f"  Problema {i}: FAIL ({errore})")

n = len(PROBLEMI)
print(f"\npass@1 = {passati}/{n} = {100*passati//n}%")
