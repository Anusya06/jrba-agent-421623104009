# Kurinji Tiffin Service – AI Agent Developer JRBA

A local, deterministic customer-support agent for the fictional Kurinji Tiffin Service. Uses Python standard library plus pytest; no online model API is required.

## Setup

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Run all tests with `python -m pytest -q` and the supplied evaluation suite with `python evals.py`.

## Commands

| File | Command | Purpose |
|---|---|---|
| `rag.py` | `python rag.py "refund for late delivery"` | Search policy documents using BM25 |
| `agent.py` | `python agent.py --customer C106 "Where is my order KTS1013?"` | Run a customer conversation; pass further quoted questions for later turns |
| `evals.py` | `python evals.py` | Run the 12 official evaluation conversations and save `out/eval_report.json` |

Use `--no-guardrails` only for controlled demonstrations. Never use it for customer-facing operation.
