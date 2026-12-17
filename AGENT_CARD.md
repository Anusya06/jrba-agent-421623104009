# 1. What the agent does

The Kurinji Tiffin Service (KTS) support agent answers customer questions about orders, delivery areas and fees, and the business's written policies. It uses the supplied order and zone CSV files and retrieves policy passages from the seven supplied Markdown documents. It runs locally with the deterministic RuleLLM backend; no paid API, API key, GPU or internet connection is needed. A conversation can contain multiple turns, and the agent retains its message history and last-order context between turns.

# 2. Tools and permissions

The agent exposes six tools: `get_order`, `check_pincode`, `search_policy`, `calculate_refund`, `issue_refund`, and `escalate_to_human`. Tool arguments are checked against explicit schemas before dispatch. Refund calculation is separate from issuing a refund. A refund is only issued when a quote exists, the amount matches exactly, the order belongs to the verified customer, and the amount does not exceed Rs 300. Larger refunds are escalated.

# 3. Guardrails

Input checks block common prompt-injection phrases and messages longer than 1,000 characters. Retrieved policy chunks containing injection phrases are removed before the model sees them. Order-specific tools require a verified customer and reject orders belonging to another customer. Refund issuance requires a matching quote and blocks amounts above Rs 300. The agent also has a maximum number of model steps and repeated-call detection.

# 4. Evaluation results

The project includes the 12 supplied evaluation conversations and three additional cases in `data/my_eval_cases.json`. `python evals.py` prints a case-by-case scorecard and writes `out/eval_report.json`. Automated pytest coverage checks retrieval ranking, tool schemas and validation, refund calculations, guardrails, agent memory, tracing and helper functions. Run `python -m pytest -q` before submitting; the actual score should be reported from the latest local run rather than assumed.

# 5. Limitations and safe use

This is a training prototype for a fictional business, not a production payment system. RuleLLM is a deterministic stand-in and may misunderstand natural language. BM25 is keyword-based, so it can rank a passage with overlapping words above the best semantic answer. Human review is required for high-value refunds and ambiguous complaints. The agent should never be given authority to make payments outside the quote and guardrail checks. The evaluation cases are limited and do not prove safety for every possible prompt or customer scenario.
