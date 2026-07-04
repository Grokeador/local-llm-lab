# Estrae i docstring dell'API pubblica di pydantic -> base di conoscenza per il RAG.
# Niente scraping: usa l'introspezione della libreria installata (inspect).
import json, inspect, os
import pydantic

chunks = []
seen = set()

def add(name, obj):
    try:
        doc = inspect.getdoc(obj)
    except Exception:
        return
    if doc and name not in seen and len(doc.strip()) > 20:
        seen.add(name)
        chunks.append({"id": name, "text": f"{name}\n{doc.strip()}"})

# 1) API pubblica top-level di pydantic
for name in getattr(pydantic, "__all__", dir(pydantic)):
    obj = getattr(pydantic, name, None)
    if obj is None:
        continue
    add(f"pydantic.{name}", obj)
    # 2) metodi/attributi pubblici delle classi (es. BaseModel.model_validate)
    if inspect.isclass(obj):
        try:
            membri = inspect.getmembers(obj)
        except Exception:
            membri = []
        for m, mobj in membri:
            if m.startswith("_"):
                continue
            add(f"pydantic.{name}.{m}", mobj)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pydantic_docs.jsonl")
with open(OUT, "w", encoding="utf-8") as f:
    for c in chunks:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")

print(f"Estratti {len(chunks)} chunk di documentazione -> {os.path.basename(OUT)}")
if chunks:
    print("\nEsempio di chunk:\n" + chunks[0]["text"][:280])
