# Code Assistant — a RAG-grounded helper that doesn't hallucinate APIs

Small local LLMs confidently invent methods — or suggest **outdated** ones, because their
training knowledge is frozen in time. This is a coding assistant that answers **pydantic**
questions grounded in the library's **real v2 docstrings**, so it stops recommending
deprecated v1 APIs.

## The problem it solves — real result

Same model (`qwen-coder`, Qwen2.5-Coder-3B), same question, with and without retrieval:

> **Q: "How do I convert a pydantic model instance to a dictionary?"**

| | Answer | Verdict |
|---|---|---|
| **Without RAG** | `user.dict()` | ❌ deprecated (pydantic **v1**) |
| **With RAG** (grounded on v2 docs) | `user.model_dump()` | ✅ correct (pydantic **v2**) |

The model leans on the older API it saw most in training; grounding it in the current docs
fixes the answer — no retraining, just retrieval.

## How it works

1. **`extract_docs.py`** — introspects the *installed* pydantic package and extracts docstrings
   from its public API (~584 chunks). No scraping; the docs come from the library itself.
2. **`code_assistant.py`** — embeds the chunks with a multilingual embedding model
   (`bge-m3`, cached after the first run), retrieves the most relevant docs for a question,
   and asks the local code model to answer **using only** those docs.

## Run

```bash
ollama pull bge-m3
pip install -U pydantic
python extract_docs.py      # builds pydantic_docs.jsonl (the knowledge base)
python code_assistant.py    # runs the with / without-RAG comparison
```

## Honest limitations & next steps

- **Retrieval isn't perfect yet:** top-k sometimes returns related-but-not-exact docstrings.
  The v2 *context* still steers the answer correctly, but chunking and ranking can be improved.
- **Pydantic-specific for now:** the same approach generalizes to any library — or, more
  valuably, to a **private/internal codebase** the model has never seen, which is where
  doc-grounded code assistants matter most in production.
