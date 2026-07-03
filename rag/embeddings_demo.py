# Demo embedding: frasi simili -> vettori vicini (similarita' coseno alta).
import json, urllib.request, math

def emb(testo):
    # nomic-embed-text = modello DEDICATO agli embedding (endpoint /api/embed, campo input)
    body = json.dumps({"model": "nomic-embed-text", "input": testo}).encode()
    req = urllib.request.Request("http://localhost:11434/api/embed", body,
                                 {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))["embeddings"][0]

def cos(a, b):
    dot = sum(x*y for x, y in zip(a, b))
    na = math.sqrt(sum(x*x for x in a)); nb = math.sqrt(sum(y*y for y in b))
    return dot / (na * nb)

gatto  = emb("Il gatto dorme sul divano")
micio  = emb("Il micio riposa sul sofa")
auto   = emb("La macchina corre veloce in autostrada")

print("Dimensione di un vettore:", len(gatto), "numeri")
print("gatto  vs  micio  (significato simile) :", round(cos(gatto, micio), 3))
print("gatto  vs  auto   (significato diverso):", round(cos(gatto, auto), 3))
