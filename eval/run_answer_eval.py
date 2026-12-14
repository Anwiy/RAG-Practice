"""Answer eval (Week 2, Day 1): LLM-as-judge.

For every question in eval/eval_set.csv:
  1. retrieve the top 5 chunks (same settings as run_eval.py)
  2. generate an answer with RAG.generate_answer(), the exact prompt the chat uses
  3. two GPT-4o judges grade it:
       correctness  - CORRECT / PARTIAL / INCORRECT, against expected_answer
       faithfulness - FAITHFUL / UNFAITHFUL, against the retrieved chunks

This makes real OpenAI calls: about 48 answers + 96 judge calls per run.

Run from the project folder:
    python eval/run_answer_eval.py                     # Day 5 settings (no reranking)
    python eval/run_answer_eval.py --pool 20 --rerank  # with reranking
"""
import argparse
import csv
import datetime
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Same settings as run_eval.py, set BEFORE importing RAG.
parser = argparse.ArgumentParser()
parser.add_argument("setup", nargs="?", default="clean_context", help="chunking setup from chunking.py")
parser.add_argument("--tokenizer", default="simple", choices=["default", "simple"], help="BM25 tokenizer")
parser.add_argument("--threshold", default="0.5", help='vector similarity cut-off, or "none"')
parser.add_argument("--pool", type=int, default=5, help="candidates each retriever passes to RRF")
parser.add_argument("--rerank", action="store_true", help="rerank the fused candidates with a cross-encoder")
parser.add_argument("--decompose", action="store_true", help="split multi-part questions into sub-questions (Day 9)")
parser.add_argument("--hyde", action="store_true", help="vector search with a hypothetical answer passage (Day 9)")
ARGS = parser.parse_args()
if ARGS.rerank + ARGS.decompose + ARGS.hyde > 1:
    raise SystemExit("Use only one of --rerank, --decompose, --hyde: one change per experiment.")

os.environ["RAG_SETUP"] = ARGS.setup
os.environ["RAG_BM25_TOKENIZER"] = ARGS.tokenizer
os.environ["RAG_THRESHOLD"] = ARGS.threshold
os.environ["RAG_POOL"] = str(ARGS.pool)
os.environ["RAG_RERANK"] = "on" if ARGS.rerank else "off"
os.environ["RAG_DECOMPOSE"] = "on" if ARGS.decompose else "off"
os.environ["RAG_HYDE"] = "on" if ARGS.hyde else "off"
RUN_NAME = (f"{ARGS.setup}_tok-{ARGS.tokenizer}_thr-{ARGS.threshold}_pool-{ARGS.pool}"
            + ("_rerank" if ARGS.rerank else "") + ("_decomp" if ARGS.decompose else "") + ("_hyde" if ARGS.hyde else ""))

from langchain_openai import ChatOpenAI  # noqa: E402
from langchain_core.messages import HumanMessage  # noqa: E402
from RAG import (  # noqa: E402
    chroma_retriever, bm25_retriever, reciprocal_rank_fusion, rerank, RERANK, POOL, generate_answer, cited_numbers,
    retrieve_decomposed, DECOMPOSE, retrieve_hyde, HYDE,
)
from costs import COSTS  # noqa: E402

EVAL_FILE = "eval/eval_set.csv"
K = 5

# temperature=0 -> the same answer gets the same grade every time.
# response_format json_object -> the judge must reply with valid JSON (the prompt must contain the word "JSON").
judge_llm = ChatOpenAI(model="gpt-4o", temperature=0, callbacks=[COSTS.handler("judges")]).bind(response_format={"type": "json_object"})


# ---------------------------------------------------------------------------------------------
# Judge prompts. Placeholders like {question} are filled by fill() below, which replaces them as
# plain text, so the single { } braces in the JSON example are fine (no need to double them).
# ---------------------------------------------------------------------------------------------

CORRECTNESS_PROMPT = """You are grading a RAG system's answer.
Question: {question}
Reference answer: {expected}
System answer: {answer}

Rules:
- Compare the system answer ONLY with the reference answer. Do not use your own knowledge to judge whether a fact is true.
- Only the facts the question asks for are required. Reference details the question did not ask for (such as extra dates) are optional.
- CORRECT: contains all required facts. Extra details are fine unless they contradict the reference.
- PARTIAL: some required facts right, others missing or wrong.
- INCORRECT: required facts wrong or missing, OR the system says it lacks the information while the reference contains an answer.
- Only when the reference is exactly "REFUSE": CORRECT if the system says it lacks the information; INCORRECT if it answers anyway.
- Judge facts, not wording or length.
Reply in JSON: {"reason": "<one or two sentences>", "verdict": "CORRECT" | "PARTIAL" | "INCORRECT"}"""

# TODO (Week 2, Day 1): write the faithfulness judge prompt. Use CORRECTNESS_PROMPT as your model.
#
# It must:
#   - use the placeholders {chunks} (the 5 retrieved chunks) and {answer} (the system's answer)
#   - ask whether EVERY claim in the answer is supported by the chunks
#   - give two labels: FAITHFUL (every claim is supported) / UNFAITHFUL (at least one claim is not)
#   - a refusal ("not enough information") is FAITHFUL only if the chunks really lack the answer
#   - say that it must NOT judge whether the answer is true in the real world, only whether the chunks support it
#   - end by asking for JSON: {"reason": "...", "verdict": "FAITHFUL" | "UNFAITHFUL"}
#     (the word "JSON" must appear, or the API refuses JSON mode)
FAITHFULNESS_PROMPT = """You are an objective, strict faithfulness evaluator for a Retrieval-Augmented Generation (RAG) system. Your task is to verify whether a generated ANSWER is completely grounded in the provided CONTEXT.

EVALUATION RULES:
1. Closed-world assumption: Base your judgement ONLY on facts explicitly stated in, or directly entailed by, the CONTEXT. Do NOT use outside knowledge, common-sense assumptions, or real-world facts to validate a claim.
2. Atomic decomposition: Break the ANSWER into individual, self-contained factual claims. Resolve pronouns (replace "it" or "they" with the specific entity) so each claim stands alone. Exclude pure conversational filler (e.g., "Here is the information you requested:").
3. Strict verification: For each claim, decide whether the CONTEXT supports it:
   - true: the claim is explicitly stated in the CONTEXT, or is a direct, unambiguous paraphrase or logical entailment of it.
   - false: the claim contradicts the CONTEXT, adds external facts, exaggerates scope (e.g., changes "some" to "all"), or makes an unsupported inference.
4. Refusal handling: If the ANSWER says the CONTEXT does not contain enough information to answer the QUESTION, create a single claim for that refusal and mark it true ONLY if the CONTEXT genuinely lacks the answer; otherwise mark it false.
5. Verdict: "FAITHFUL" if every claim is supported; "UNFAITHFUL" if at least one claim is not.

#### CALIBRATION EXAMPLES

Example 1 (subtle extrapolation -> UNFAITHFUL)
CONTEXT: "Acme Corp's Q3 revenue grew by 12% year-over-year, driven primarily by enterprise cloud subscriptions."
QUESTION: "Why did Acme Corp's revenue grow in Q3?"
ANSWER: "Acme Corp's Q3 revenue rose 12% year-over-year because enterprise cloud subscriptions doubled."
OUTPUT:
{
  "claims": [
    {"claim": "Acme Corp's Q3 revenue rose 12% year-over-year.", "evidence": "Acme Corp's Q3 revenue grew by 12% year-over-year", "reasoning": "Directly stated in the context.", "supported": true},
    {"claim": "Acme Corp's enterprise cloud subscriptions doubled in Q3.", "evidence": "driven primarily by enterprise cloud subscriptions", "reasoning": "The context names cloud subscriptions as the main driver but never says they doubled.", "supported": false}
  ],
  "reason": "The claim that cloud subscriptions doubled is not in the context.",
  "verdict": "UNFAITHFUL"
}

Example 2 (valid synthesis -> FAITHFUL)
CONTEXT: "Server A runs Ubuntu 22.04 and has 64GB RAM. Server B runs Ubuntu 22.04 and has 32GB RAM."
QUESTION: "Do both servers use the same OS?"
ANSWER: "Yes, both Server A and Server B operate on Ubuntu 22.04."
OUTPUT:
{
  "claims": [
    {"claim": "Server A operates on Ubuntu 22.04.", "evidence": "Server A runs Ubuntu 22.04", "reasoning": "Explicitly stated in the context.", "supported": true},
    {"claim": "Server B operates on Ubuntu 22.04.", "evidence": "Server B runs Ubuntu 22.04", "reasoning": "Explicitly stated in the context.", "supported": true}
  ],
  "reason": "Both claims are stated directly in the context.",
  "verdict": "FAITHFUL"
}

#### INPUT
QUESTION: {question}

CONTEXT:
{chunks}

ANSWER: {answer}

#### OUTPUT FORMAT
Respond strictly with valid JSON matching this schema:
{
  "claims": [
    {"claim": "string", "evidence": "string (exact quote from CONTEXT, or 'NONE')", "reasoning": "string", "supported": true or false}
  ],
  "reason": "string (one or two sentences: which claims are unsupported, or why all are supported)",
  "verdict": "FAITHFUL" or "UNFAITHFUL"
}
"""


def fill(template, **values):
    """Replace {name} placeholders with values, as plain text."""
    for name, value in values.items():
        template = template.replace("{" + name + "}", str(value))
    return template


def judge(prompt):
    """Ask the judge; return (verdict, reason). Returns ("ERROR", ...) if the reply can't be read."""
    reply = judge_llm.invoke([HumanMessage(content=prompt)]).content
    try:
        data = json.loads(reply)
        return str(data.get("verdict", "ERROR")).upper().strip(), str(data.get("reason", ""))
    except json.JSONDecodeError:
        return "ERROR", f"Could not parse judge reply: {reply[:200]}"


def retrieve_top5(question):
    """The same top 5 chunks the chat would send to GPT-4o. Returns (sub_questions or None, docs, hyde_passage or None)."""
    if DECOMPOSE == "on":
        return (*retrieve_decomposed(question, k=K), None)
    if HYDE == "on":
        passage, _, docs = retrieve_hyde(question, k=K)
        return None, docs, passage
    vector_docs = chroma_retriever.invoke(question)
    bm25_docs = bm25_retriever.invoke(question)
    if RERANK == "on":
        candidates = reciprocal_rank_fusion(vector_docs, bm25_docs, k=2 * POOL)
        return None, rerank(question, candidates, top_n=K), None
    return None, reciprocal_rank_fusion(vector_docs, bm25_docs, k=K), None


def main():
    if FAITHFULNESS_PROMPT.strip() == "TODO":
        raise SystemExit("Write FAITHFULNESS_PROMPT in eval/run_answer_eval.py first.")

    with open(EVAL_FILE, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    print(f"Run: {RUN_NAME}. Answering and judging {len(rows)} questions (this calls the OpenAI API)\n")

    results = []
    for i, r in enumerate(rows, 1):
        sub_questions, docs, hyde_passage = retrieve_top5(r["question"])
        answer = generate_answer(r["question"], docs)
        cited = cited_numbers(answer)                                  # step 5: free citation check
        bad_cites = [n for n in cited if not 1 <= n <= len(docs)]
        chunks = "\n\n".join(f"[Chunk {n}]\n{d.page_content}" for n, d in enumerate(docs, 1))

        c_verdict, c_reason = judge(fill(CORRECTNESS_PROMPT, question=r["question"],
                                         expected=r["expected_answer"], answer=answer))
        f_verdict, f_reason = judge(fill(FAITHFULNESS_PROMPT, question=r["question"], chunks=chunks, answer=answer))

        results.append({
            "id": r["id"], "category": r["category"], "question": r["question"],
            "expected_answer": r["expected_answer"], "answer": answer,
            "correctness": c_verdict, "correctness_reason": c_reason,
            "faithfulness": f_verdict, "faithfulness_reason": f_reason,
            "sub_questions": " || ".join(sub_questions) if sub_questions else "",
            "hyde_passage": " ".join(hyde_passage.split()) if hyde_passage else "",
            "citations": " ".join(str(n) for n in cited),
            "bad_citations": " ".join(str(n) for n in bad_cites),
            "human_label": "",  # spot check: write CORRECT / PARTIAL / INCORRECT yourself for 10 rows
        })
        print(f"[{i:>2}/{len(rows)}] {r['id']}  {c_verdict:<9} {f_verdict}")

    # ---------------- summary ----------------
    points = {"CORRECT": 1.0, "PARTIAL": 0.5, "INCORRECT": 0.0}
    in_scope = [x for x in results if x["category"] != "out_of_scope"]
    refusals = [x for x in results if x["category"] == "out_of_scope"]

    score = sum(points.get(x["correctness"], 0) for x in in_scope) / len(in_scope)
    counts = Counter(x["correctness"] for x in in_scope)
    faithful = sum(1 for x in results if x["faithfulness"] == "FAITHFUL") / len(results)
    refused_ok = sum(1 for x in refusals if x["correctness"] == "CORRECT")
    false_refusals = [x["id"] for x in in_scope if "don't have enough information" in x["answer"].lower()]

    print(f"\nIn-scope questions: {len(in_scope)}")
    print(f"  correctness score     {score:.2f}   (CORRECT=1, PARTIAL=0.5, INCORRECT=0)")
    print(f"  CORRECT {counts['CORRECT']}  PARTIAL {counts['PARTIAL']}  INCORRECT {counts['INCORRECT']}"
          + (f"  ERROR {counts['ERROR']}" if counts["ERROR"] else ""))
    print(f"  refused although answerable: {len(false_refusals)} {false_refusals}")
    uncited = [x["id"] for x in in_scope if x["id"] not in false_refusals and not x["citations"]]
    bad = [x["id"] for x in results if x["bad_citations"]]
    print(f"  answered without any citation: {len(uncited)} {uncited}")
    print(f"  invalid citation numbers: {len(bad)} {bad}")
    print(f"Faithful (all {len(results)} answers): {faithful:.2f}")
    print(f"Out-of-scope refused correctly: {refused_ok} / {len(refusals)}")
    errors = [x["id"] for x in results if "ERROR" in (x["correctness"], x["faithfulness"])]
    if errors:
        print(f"Judge errors (unreadable replies, check these rows by hand): {errors}")

    print("\nDiagnosis (in-scope):      FAITHFUL  UNFAITHFUL")
    for label in ["CORRECT", "PARTIAL", "INCORRECT"]:
        f_n = sum(1 for x in in_scope if x["correctness"] == label and x["faithfulness"] == "FAITHFUL")
        u_n = sum(1 for x in in_scope if x["correctness"] == label and x["faithfulness"] == "UNFAITHFUL")
        print(f"  {label:<24}{f_n:>8}  {u_n:>10}")

    print("\nCorrectness score by category")
    for cat in sorted({x["category"] for x in results}):
        cat_rows = [x for x in results if x["category"] == cat]
        cat_score = sum(points.get(x["correctness"], 0) for x in cat_rows) / len(cat_rows)
        print(f"  {cat:<15}{len(cat_rows):>3}  {cat_score:.2f}")

    os.makedirs("eval/results", exist_ok=True)
    out = f"eval/results/answers_{datetime.datetime.now().strftime('%Y-%m-%d_%H%M')}_{RUN_NAME}.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)
    print(f"\nAnswers, verdicts and reasons saved to {out}")
    COSTS.report(f"run_answer_eval {RUN_NAME}")
    COSTS.save(f"run_answer_eval {RUN_NAME}")


if __name__ == "__main__":
    main()
