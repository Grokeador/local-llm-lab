# Security Code Reviewer: analizza un file (Python/PHP) e segnala vulnerabilita' comuni,
# ancorando l'analisi a una knowledge base OWASP/CWE (RAG) per evitare allucinazioni.
# Uso:  python review.py <percorso_file>
import json, os, sys, math, urllib.request

BASE  = os.path.dirname(os.path.abspath(__file__))
KB    = os.path.join(BASE, "vulns.jsonl")
CACHE = os.path.join(BASE, "vulns_index.json")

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
    entries = [json.loads(l) for l in open(KB, encoding="utf-8")]
    if os.path.exists(CACHE):
        return json.load(open(CACHE, encoding="utf-8"))
    print(f"Indicizzo {len(entries)} regole di sicurezza con bge-m3 (una tantum)...")
    for e in entries:
        e["emb"] = emb(e["text"])
    json.dump(entries, open(CACHE, "w", encoding="utf-8"))
    return entries

INDICE = carica_indice()

def lingua(path):
    return {".py": "python", ".php": "php"}.get(os.path.splitext(path)[1].lower(), "unknown")

def rivedi(path):
    code = open(path, encoding="utf-8", errors="ignore").read()
    lang = lingua(path)
    cand = [e for e in INDICE if lang in e["langs"]] or INDICE
    # KB piccola (entra nel contesto): usiamo TUTTE le regole della lingua come checklist,
    # solo ordinate per rilevanza. Il RAG-retrieval "top-k" serve quando la KB e' troppo
    # grande per il contesto: qui troncarla farebbe perdere vulnerabilita' reali.
    cv = emb(code[:4000])                       # embedding del codice (troncato se lungo)
    top = sorted(cand, key=lambda e: cos(cv, e["emb"]), reverse=True)
    regole = "\n".join(f"- {e['id']} {e['title']}: {e['text']}" for e in top)
    system = ("You are a rigorous security code reviewer. Analyze the code ONLY for the listed "
              "vulnerability patterns. For each REAL issue found: state the CWE id and name, quote the "
              "exact risky line, explain the risk in one sentence, and give a corrected version. "
              "If a pattern does not apply, do not mention it. Never invent issues outside the list.")
    prompt = (f"Known vulnerability patterns (from OWASP/CWE):\n{regole}\n\n"
              f"{lang.upper()} code to review ({os.path.basename(path)}):\n```{lang}\n{code}\n```\n\n"
              f"Security review (list each finding):")
    out = post("http://localhost:11434/api/generate",
               {"model": "qwen-coder", "prompt": prompt, "system": system, "stream": False,
                "options": {"temperature": 0.1, "num_predict": 1024}})["response"].strip()
    print("="*64)
    print(f"SECURITY REVIEW: {path}  [{lang}]")
    print("="*64)
    print(out)
    print("\n[nota] Primo filtro AI: verifica sempre manualmente. Un 3B trova le vulnerabilita' comuni, non tutte.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python review.py <percorso_file.py|.php>")
    else:
        rivedi(sys.argv[1])
