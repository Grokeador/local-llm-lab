# Coding assistant con RAG: risponde a domande su pydantic GROUNDED sui docstring v2 reali.
# Dimostra l'anti-allucinazione: confronto SENZA rag (memoria del modello, rischio v1)
# vs CON rag (documentazione v2 recuperata).
import json, os, math, urllib.request

BASE  = os.path.dirname(os.path.abspath(__file__))
DOCS  = os.path.join(BASE, "pydantic_docs.jsonl")
CACHE = os.path.join(BASE, "pydantic_index.json")   # embedding calcolati una volta e riusati

def post(url, payload):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))

def emb(text):
    return post("http://localhost:11434/api/embed", {"model": "bge-m3", "input": text})["embeddings"][0]

def cos(a, b):
    dot = sum(x*y for x, y in zip(a, b))
    na = math.sqrt(sum(x*x for x in a)); nb = math.sqrt(sum(y*y for y in b))
    return dot/(na*nb) if na and nb else 0.0

def carica_indice():
    chunks = [json.loads(l) for l in open(DOCS, encoding="utf-8")]
    if os.path.exists(CACHE):
        print("Indice caricato dalla cache.")
        return json.load(open(CACHE, encoding="utf-8"))
    print(f"Indicizzo {len(chunks)} chunk con bge-m3 (UNA TANTUM, qualche minuto su CPU)...")
    idx = []
    for i, c in enumerate(chunks, 1):
        c["emb"] = emb(c["text"]); idx.append(c)
        if i % 50 == 0: print(f"  ...{i}/{len(chunks)}")
    json.dump(idx, open(CACHE, "w", encoding="utf-8"))
    print("Indice salvato in cache (i prossimi avvii saranno istantanei).")
    return idx

INDICE = carica_indice()

def recupera(domanda, k=3):
    qv = emb(domanda)
    return sorted(INDICE, key=lambda c: cos(qv, c["emb"]), reverse=True)[:k]

def chiedi(prompt, system):
    return post("http://localhost:11434/api/generate",
                {"model": "qwen-coder", "prompt": prompt, "system": system,
                 "stream": False, "options": {"temperature": 0.1, "num_predict": 220}})["response"].strip()

def rispondi(domanda, con_rag):
    if con_rag:
        docs = recupera(domanda)
        contesto = "\n\n".join(d["text"] for d in docs)
        system = ("Sei un assistente Python. Rispondi USANDO SOLO la documentazione pydantic v2 fornita. "
                  "Se un metodo non compare nella documentazione, dillo invece di inventarlo.")
        prompt = f"Documentazione pydantic v2:\n{contesto}\n\nDomanda: {domanda}\nRispondi con codice v2 corretto:"
        return chiedi(prompt, system), [d["id"] for d in docs]
    return chiedi(domanda, "Sei un assistente Python esperto di pydantic."), None

if __name__ == "__main__":
    domanda = "Come converto un'istanza di un modello pydantic in un dizionario?"
    print("\n" + "="*64 + f"\nDOMANDA: {domanda}\n" + "="*64)
    senza, _ = rispondi(domanda, con_rag=False)
    print("\n--- SENZA RAG (solo memoria del modello) ---\n" + senza)
    con, fonti = rispondi(domanda, con_rag=True)
    print("\n--- CON RAG (grounded sui docs v2) ---\n" + con)
    print("\n[fonti recuperate]: " + ", ".join(fonti))
