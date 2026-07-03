# Mini-RAG em PORTUGUÊS (Brasil): bge-m3 (multilíngue) para entender pt-BR coloquial.
import json, urllib.request, math

def post(url, payload):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))

def emb(texto):
    # bge-m3 e' multilingue e NAO precisa de prefixo (ao contrario do nomic).
    return post("http://localhost:11434/api/embed",
                {"model": "bge-m3", "input": texto})["embeddings"][0]

def cos(a, b):
    dot = sum(x*y for x, y in zip(a, b))
    na = math.sqrt(sum(x*x for x in a)); nb = math.sqrt(sum(y*y for y in b))
    return dot / (na * nb)

# --- Cardápio (os FATOS, com preços em reais). Ajuste com os seus reais. ---
CARDAPIO = [
    "Extra Defumado: hamburguer de carne grelhada, cheddar duplo e cebola caramelizada. Preco 25 reais.",
    "Fogo Carioca: hamburguer picante com jalapenos e molho de pimenta malagueta. Preco 27 reais.",
    "Verde Tropical: hamburguer vegetariano de feijao preto e banana-da-terra frita. Preco 23 reais.",
    "Frango Dourado: hamburguer de frango crocante com maionese de ervas. Preco 25 reais.",
    "Nutella Burger: sobremesa com pao quente, mussarela e Nutella cremosa. Preco 15 reais.",
    "Limonada suica: bebida gelada e cremosa de limao. Preco 9 reais.",
    "Batata rustica: acompanhamento de batatas rusticas crocantes. Preco 12 reais.",
    "Horario: abrimos todos os dias das 18h as 24h.",
]

print("Indexando o cardapio...", end=" ")
INDICE = [(linha, emb(linha)) for linha in CARDAPIO]
print("pronto.\n")

def recuperar(pergunta):
    pv = emb(pergunta)
    return sorted(INDICE, key=lambda x: cos(pv, x[1]), reverse=True)[0]

def responder(pergunta):
    fato, _ = recuperar(pergunta)
    # SYSTEM severo: doma o "coder" para responder como atendente (e NAO escrever codigo).
    sistema = ("Voce e um atendente simpatico de uma hamburgueria. Responda em portugues, "
               "em UMA frase curta e cordial, usando SOMENTE a informacao do cardapio e "
               "incluindo o preco. NUNCA escreva codigo nem blocos de codigo.")
    prompt = f"Cardapio: {fato}\nCliente: {pergunta}\nAtendente:"
    out = post("http://localhost:11434/api/generate",
               {"model": "qwen-coder", "prompt": prompt, "system": sistema, "stream": False,
                "options": {"temperature": 0.4, "num_predict": 80}})["response"].strip()
    return fato, out

# Perguntas COLOQUIAIS (para testar o entendimento de pt-BR):
for p in ["tem algo que arde na boca?",
          "quanto custa a sobremesa?",
          "que horas voces abrem?"]:
    fato, resp = responder(p)
    print(f"PERGUNTA: {p}")
    print(f"  [RECUPERADO] {fato}")
    print(f"  [RESPOSTA]   {resp}\n")
