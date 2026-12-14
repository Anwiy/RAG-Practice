"""Token and cost tracking (Day 10).

Counts what every API call costs, using the token usage OpenAI already sends back
with each response. Counting itself is free: it makes no extra API calls.

Usage:
    from costs import COSTS
    llm = ChatOpenAI(model="gpt-4o", callbacks=[COSTS.handler("generator")])
    ...
    COSTS.report("my run")      # prints a table of calls, tokens and $ per label/model
    COSTS.save("my run")        # appends the same numbers to logs/costs.jsonl

Not counted: query embeddings (one tiny call per question, about a millionth of a dollar).
"""
import datetime
import json
import os

from langchain_core.callbacks import BaseCallbackHandler

# US$ per 1M tokens.
# Source: third-party pricing pages checked 2026-12-14. VERIFY on OpenAI's official pricing page
# and correct these numbers if they differ: the report is only as right as this table.
PRICES = {
    "gpt-4o-mini":            {"input": 0.15, "cached_input": 0.075, "output": 0.60},
    "gpt-4o":                 {"input": 2.50, "cached_input": 1.25,  "output": 10.00},
    "text-embedding-3-small": {"input": 0.02, "cached_input": 0.02,  "output": 0.0},
}


def price_for(model):
    """Longest matching prefix, so "gpt-4o-mini-2024-07-18" uses gpt-4o-mini, not gpt-4o."""
    matches = [name for name in PRICES if model and model.startswith(name)]
    return PRICES[max(matches, key=len)] if matches else None


def count_tokens(texts):
    """Count tokens the way OpenAI's text-embedding-3 models do (cl100k_base)."""
    import tiktoken
    encoding = tiktoken.get_encoding("cl100k_base")
    return sum(len(encoding.encode(t)) for t in texts)


class _Handler(BaseCallbackHandler):
    """LangChain calls on_llm_end after every LLM call; we read the token usage from it."""

    def __init__(self, tracker, label):
        self.tracker, self.label = tracker, label

    def on_llm_end(self, response, **kwargs):
        model, inp, out, cached = None, 0, 0, 0
        try:
            message = response.generations[0][0].message
            usage = message.usage_metadata or {}
            inp, out = usage.get("input_tokens", 0), usage.get("output_tokens", 0)
            cached = (usage.get("input_token_details") or {}).get("cache_read", 0) or 0
            model = (message.response_metadata or {}).get("model_name")
        except (AttributeError, IndexError, TypeError):
            pass
        if not inp and response.llm_output:  # fallback: older response format
            usage = response.llm_output.get("token_usage", {}) or {}
            inp, out = usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)
            cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens", 0) or 0
        if not model and response.llm_output:
            model = response.llm_output.get("model_name")
        self.tracker.add(self.label, model or "unknown", inp, out, cached)


class CostTracker:
    def __init__(self):
        self.usage = {}  # (label, model) -> {"calls", "input", "cached", "output"}

    def handler(self, label):
        return _Handler(self, label)

    def add(self, label, model, input_tokens, output_tokens=0, cached_tokens=0, calls=1):
        u = self.usage.setdefault((label, model), {"calls": 0, "input": 0, "cached": 0, "output": 0})
        u["calls"] += calls
        u["input"] += input_tokens
        u["cached"] += cached_tokens
        u["output"] += output_tokens

    def add_embedding(self, label, tokens, model="text-embedding-3-small"):
        self.add(label, model, tokens)

    @staticmethod
    def _cost(model, u):
        p = price_for(model)
        if p is None:
            return None
        uncached = u["input"] - u["cached"]
        return (uncached * p["input"] + u["cached"] * p["cached_input"] + u["output"] * p["output"]) / 1_000_000

    def total(self):
        return sum(self._cost(m, u) or 0 for (_, m), u in self.usage.items())

    def report(self, title=""):
        print(f"\n--- Cost report{': ' + title if title else ''} ---")
        if not self.usage:
            print("  no API calls counted ($0.00)")
            return
        print(f"  {'label':<22}{'model':<26}{'calls':>6}{'input':>11}{'cached':>9}{'output':>9}{'US$':>10}")
        for (label, model), u in sorted(self.usage.items()):
            c = self._cost(model, u)
            print(f"  {label:<22}{model[:25]:<26}{u['calls']:>6}{u['input']:>11,}{u['cached']:>9,}{u['output']:>9,}"
                  f"{'unknown price' if c is None else f'{c:.4f}':>10}")
        print(f"  {'TOTAL':<22}{'':<26}{'':>6}{'':>11}{'':>9}{'':>9}{self.total():>10.4f}")
        print("  (prices from costs.PRICES: verify them on OpenAI's pricing page; query embeddings not counted)")

    def save(self, title):
        os.makedirs("logs", exist_ok=True)
        record = {
            "time": datetime.datetime.now().isoformat(timespec="seconds"),
            "run": title,
            "total_usd": round(self.total(), 6),
            "by": [{"label": l, "model": m, **u, "usd": None if self._cost(m, u) is None else round(self._cost(m, u), 6)}
                   for (l, m), u in sorted(self.usage.items())],
        }
        with open("logs/costs.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")


COSTS = CostTracker()
