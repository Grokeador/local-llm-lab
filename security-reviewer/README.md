# Security Code Reviewer (local LLM + RAG)

A small, **fully local** security code reviewer for Python and PHP. It scans a source
file, flags common **OWASP / CWE** vulnerabilities, quotes the exact risky line, explains
the risk, and proposes a fixed version — grounding every finding in a curated knowledge
base so the model reports real patterns instead of hallucinating.

Runs 100% offline on CPU via [Ollama](https://ollama.com). No code or data leaves the machine.

## Why this design

- **Right tool for the task.** The generation model is `qwen-coder` (Qwen2.5-Coder-3B):
  a model *specialized in reading code* — the correct choice for analyzing source, unlike a
  general chat model.
- **RAG grounding.** A knowledge base of 13 CWE patterns (`vulns.jsonl`) is embedded with
  `bge-m3` and injected into the prompt. The model is told to report **only** the listed
  patterns → far fewer false positives / invented CWEs than an ungrounded 3B.
- **Small KB → full checklist, not top-k.** Because the KB fits in the context window, all
  language-relevant rules are passed (ranked by similarity), never truncated. Top-k retrieval
  is for KBs too large to fit — here truncating would *drop real vulnerabilities* (learned the
  hard way: an early top-5 cutoff missed XSS, command injection and error exposure).

## How it works

```
source file  →  detect language (.py/.php)
             →  embed code (bge-m3)                        ┐
             →  rank CWE rules by similarity  ── RAG ──────┤
             →  inject matched rules into the prompt       ┘
             →  qwen-coder reviews, grounded in the rules  →  findings + fixes
```

## Requirements

- [Ollama](https://ollama.com) running locally
- Models:
  ```
  ollama pull bge-m3
  ollama create qwen-coder -f ../modelfiles/qwen-coder-v8.Modelfile   # needs the Qwen2.5-Coder-3B GGUF
  ```
- Python 3.10+ (standard library only — no pip dependencies)

## Usage

```
python review.py <path/to/file.py|.php>
```

First run indexes the 13 KB rules once (cached to `vulns_index.json`), then reviews.

## Example

Running it on the bundled `sample_vuln.php` (a file with planted vulnerabilities) detects:
hardcoded credentials (CWE-798), SQL injection (CWE-89), XSS (CWE-79), PHP file inclusion
(CWE-98), OS command injection (CWE-78), weak password hashing / MD5 (CWE-327) and error
exposure (CWE-209) — each with the risky line, the risk, and a corrected version.

## Files

| File | Purpose |
|------|---------|
| `review.py` | the reviewer (RAG orchestration + Ollama calls) |
| `vulns.jsonl` | knowledge base: 13 OWASP/CWE patterns (detection + fix) |
| `sample_vuln.php` | test file with planted vulnerabilities |

## Honest limitations

A 3B model is a **first-pass filter**, not a replacement for a human auditor or a dedicated
SAST tool: it catches common patterns, not every vulnerability, and findings must be verified
manually. The value is a fast, private, explainable triage that runs anywhere — no cloud, no API keys.
