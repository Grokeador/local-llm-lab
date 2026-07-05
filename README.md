# Local LLM Lab — Optimizing & Customizing a Small LLM on Modest Hardware

A hands-on learning project: take **one small local LLM** (Qwen2.5-Coder-3B) and squeeze real
value out of it on a **constrained laptop** (Intel i5-8265U, **no dedicated GPU, 8 GB RAM**) —
through configuration, quantization, fine-tuning (LoRA) and retrieval (RAG).

> **About this project.** This is a *learning lab*, built end-to-end with AI-assisted coding.
> I led the direction, the decisions, the testing and the debugging — including finding and
> fixing real issues the assistant missed. The point wasn't to ship a product, but to
> **understand every layer** of running and customizing an LLM, and to be able to critically
> evaluate AI-generated technical work rather than just run it.

## Why it's interesting

Everything here is shaped by one honest constraint: **no GPU, 8 GB RAM.** That forces real
engineering trade-offs instead of "just throw hardware at it" — and makes the *why* behind each
choice visible.

## What's inside

| Folder | What it is |
|---|---|
| [`modelfiles/`](modelfiles/) | Ollama Modelfiles: a tuned coding model (`qwen-coder-v8`), a **security-aware v9**, an autocomplete/FIM variant, and the fine-tuned assistant. |
| [`lora/`](lora/) | A LoRA fine-tuning experiment: the training dataset (JSONL) + a ready-to-run **Google Colab notebook** (Unsloth). |
| [`rag/`](rag/) | A working **RAG** pipeline (retrieval + generation) and an embeddings demo, using a multilingual embedding model. |
| [`eval/`](eval/) | A tiny **pass@1 benchmark** that *executes* generated code instead of judging it by eye. |
| [`code-assistant/`](code-assistant/) | A **RAG-grounded pydantic helper** that answers with the correct v2 API instead of hallucinating deprecated v1 methods. |
| [`rag-docs/`](rag-docs/) | A **curated knowledge base** (OWASP Top 10, secure-coding Python/PHP, stdlib/JSON references) written as retrieval-friendly cheat sheets for an Open WebUI coding assistant. |

## Results — honest

- **Model optimization:** settled on `Q4_K_M` quantization + tuned sampling/anti-loop parameters
  as the sweet spot for this hardware (~11–12 tokens/s, the CPU ceiling). Experimented with
  *targeted 2-bit quantization* (protecting code-critical tensors, compressing the bulk) —
  same quality at −28% size, but slower to decode on CPU, so not adopted.
- **LoRA fine-tune:** trained an "assistant persona" LoRA end-to-end. Result was **weak** — with
  only 25 training examples the style didn't imprint strongly. This is the real lesson:
  **dataset quantity/quality is the #1 lever** in fine-tuning. Documented rather than hidden.
- **RAG:** **works.** With the right *multilingual* embedding model, retrieval correctly finds
  the relevant fact even for colloquial queries, and generation stays grounded (correct facts,
  no hallucinated prices).
- **Security persona (v9):** rebuilt the coding model with a security-aware system prompt and
  verified it with trap prompts. It now writes parameterized SQL unprompted — but the same tests
  also exposed the *limits* of prompting a 3B (see lessons below), which is what motivated the
  curated `rag-docs/` knowledge base.

## Lessons learned the hard way (the debugging that taught the most)

- **Template mismatch:** an Unsloth-exported GGUF loaded into Ollama with a bare
  `TEMPLATE {{ .Prompt }}` → empty/garbled answers. Fix: set the explicit ChatML template + stop
  tokens. *Lesson: the "envelope" (chat template) matters as much as the weights.*
- **The same bug, silent this time:** the tuned coding model *also* had the bare template — but
  it "worked", so nobody noticed that the SYSTEM prompt was being silently ignored. Proof after
  the fix: the model started quoting rules that exist only in the SYSTEM. *Lesson: a model that
  answers well is not proof that your configuration is reaching it — test with a prompt only the
  SYSTEM could explain.*
- **A system prompt changes behavior, not knowledge:** the security persona passed a SQL-injection
  trap (parameterized query, unprompted), then confidently *invented a web API* for a ping task —
  and recited SQL advice in code with no database. A 3B fills knowledge gaps by hallucinating,
  and no prompt fixes that. *Lesson: persona → behavior; RAG → knowledge. Don't ask one lever to
  do the other's job.*
- **Embedding model ≠ any model:** a mostly-English embedding model failed on colloquial queries
  in another language (all cosine scores crushed into a narrow band = no discrimination).
  Switching to a **multilingual** embedder fixed retrieval. *Lesson: for RAG, the embedder must
  understand the language of your data.*
- **Right tool for the job:** a *code* model, asked to chat with a customer, writes code. RAG has
  two parts (retrieval + generation) and each needs the right kind of model.
- **KV cache precision:** quantizing the KV cache too aggressively corrupted output over long
  contexts (errors accumulate as cached values are reused). Keeping it at higher precision fixed it.

## Stack

`Ollama` · `llama.cpp` · `Unsloth` (LoRA on Colab) · `bge-m3` (multilingual embeddings) ·
`Qwen2.5-Coder-3B` · Python

## Reproduce

Model weights (`*.gguf`) are **not** committed (too large). To rebuild the tuned model:

```bash
# 1. get the base model
ollama pull qwen2.5-coder:3b        # or the GGUF referenced in the Modelfile
# 2. build the customized model from the recipe
ollama create qwen-coder:v8 -f modelfiles/qwen-coder-v8.Modelfile
ollama create qwen-coder:v9 -f modelfiles/qwen-coder-v9.Modelfile   # security-aware, ChatML fixed
# 3. RAG demo (needs a multilingual embedder)
ollama pull bge-m3
python rag/rag_demo_pt.py
```

## License

MIT — see [LICENSE](LICENSE).
