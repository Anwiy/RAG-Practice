"""Retrieval eval (Day 3, extended on Day 5).

Scores vector, BM25 and hybrid retrieval against eval/eval_set.csv and reports
hit@5 and MRR for each. Without --recall it makes NO LLM calls: this measures retrieval only.
With --recall (Day 10) a GPT-4o judge also scores LLM-based context recall (RAGAS-style).

Run from the project folder:
    python eval/run_eval.py                          # clean setup, default settings
    python eval/run_eval.py baseline                 # any setup name from chunking.py
    python eval/run_eval.py clean --tokenizer simple # BM25 with bm25_tokenize()
    python eval/run_eval.py clean --threshold none   # vector search without the 0.5 cut-off
    python eval/run_eval.py clean --pool 10          # each retriever passes 10 candidates to RRF
    python eval/run_eval.py --pool 10 --rerank       # rerank the fused candidates (Day 6)
    python eval/run_eval.py --recall                 # + LLM context recall on the main list (Day 10, costs API calls)
"""
import argparse
import csv
import datetime
import json
import os
import re
import sys
import time

# Let this script import RAG.py, which lives one folder up.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Pick all settings BEFORE importing RAG, because RAG reads them on import.
parser = argparse.ArgumentParser()
parser.add_argument("setup", nargs="?", default="clean_context", help="chunking setup from chunking.py")
parser.add_argument("--tokenizer", default="simple", choices=["default", "simple"], help="BM25 tokenizer")
parser.add_argument("--threshold", default="0.5", help='vector similarity cut-off, or "none"')
parser.add_argument("--pool", type=int, default=5, help="candidates each retriever passes to RRF")
parser.add_argument("--rerank", action="store_true", help="rerank the fused candidates with a cross-encoder")
parser.add_argument("--decompose", action="store_true", help="split multi-part questions into sub-questions (Day 9)")
parser.add_argument("--hyde", action="store_true", help="vector search with a hypothetical answer passage (Day 9)")
parser.add_argument("--recall", action="store_true", help="also judge LLM context recall on the main list (Day 10)")
ARGS = parser.parse_args()
if ARGS.rerank + ARGS.decompose + ARGS.hyde > 1:
    raise SystemExit("Use only one of --rerank, --decompose, --hyde: one change per experiment.")

SETUP = ARGS.setup
os.environ["RAG_SETUP"] = SETUP
os.environ["RAG_BM25_TOKENIZER"] = ARGS.tokenizer
os.environ["RAG_THRESHOLD"] = ARGS.threshold
os.environ["RAG_POOL"] = str(ARGS.pool)
os.environ["RAG_RERANK"] = "on" if ARGS.rerank else "off"
os.environ["RAG_DECOMPOSE"] = "on" if ARGS.decompose else "off"
os.environ["RAG_HYDE"] = "on" if ARGS.hyde else "off"
RUN_NAME = (f"{SETUP}_tok-{ARGS.tokenizer}_thr-{ARGS.threshold}_pool-{ARGS.pool}"
            + ("_rerank" if ARGS.rerank else "") + ("_decomp" if ARGS.decompose else "") + ("_hyde" if ARGS.hyde else "")
            + ("_recall" if ARGS.recall else ""))
from RAG import (  # noqa: E402
    chroma_retriever, bm25_retriever, reciprocal_rank_fusion, rerank, RERANK, POOL, retrieve_decomposed, DECOMPOSE,
    retrieve_hyde, HYDE,
)
from costs import COSTS  # noqa: E402

K = 5
EVAL_FILE = "eval/eval_set.csv"


def normalize(text):
    """TODO 1 (about 3 lines).

    Make text comparable despite the messy PDF formatting:
      - lowercase it
      - turn non-breaking spaces ('\\xa0') into normal spaces
      - collapse every run of whitespace (spaces, newlines, tabs) into ONE space
      - strip leading/trailing spaces

    normalize("US$7.5\\xa0 million\\n(equivalent") -> "us$7.5 million (equivalent"
    Hint: re.sub(r"\\s+", " ", ...)
    """
    text = text.lower().replace("\xa0", " ")   # lowercase + turn non-breaking spaces into normal ones
    text = re.sub(r"\s+", " ", text)           # any run of spaces/newlines/tabs -> one space
    return text.strip()


def hit_rank(chunks, evidence):
    """TODO 2 (about 8 lines).

    chunks:   list of NORMALIZED chunk texts, in rank order (best first)
    evidence: list of NORMALIZED evidence phrases (usually 1, sometimes 2)

    Return the 1-based rank at which ALL evidence phrases have been seen
    in chunks[:rank]. Return None if some phrase never shows up.

    Examples:
      evidence ["a"],      "a" in chunk 3                  -> 3
      evidence ["a", "b"], "a" in chunk 1, "b" in chunk 4  -> 4
      evidence ["a", "b"], "a" in chunk 2, "b" nowhere     -> None
    """
    remaining = set(evidence)                # phrases we still need to find
    for rank, chunk in enumerate(chunks, start=1):
        # drop every phrase that appears in this chunk
        remaining = {phrase for phrase in remaining if phrase not in chunk}
        if not remaining:                    # all phrases seen by this rank
            return rank
    return None                              # at least one phrase never showed up


# ---------------------------------------------------------------------------------------------
# LLM-based context recall (Day 10). Used only with --recall.
# Question: are the FACTS of the expected answer in the retrieved chunks?
# (hit@5 only checks one exact evidence phrase, so it under-scores q33 / q44.)
# ---------------------------------------------------------------------------------------------

# TODO (Day 10): write the context recall judge prompt.
# It must:
#   - use the placeholders {question}, {reference} (the expected answer) and {chunks} (the retrieved chunks)
#   - break the REFERENCE answer (not a system answer) into atomic claims, and state your choice:
#     only the claims needed to answer the question (recommended), or every claim
#   - mark a claim supported only if the chunks state it or directly imply it; NO outside knowledge
#   - count a comparison conclusion ("so X was first") as supported when the facts it rests on are supported
#   - contain the word JSON and ask for exactly:
#     {"claims": [{"claim": "...", "supported": true, "evidence": "exact quote or NONE"}], "reason": "..."}
#   - invented examples only: nothing from eval/eval_set.csv
CONTEXT_RECALL_PROMPT = """You are a strict retrieval evaluator measuring CONTEXT RECALL. Your task is to determine whether the retrieved CHUNKS contain all the facts from the REFERENCE answer needed to answer the QUESTION.

EVALUATION RULES
1. Question-Focused Claim Decomposition:
   - First read the QUESTION to identify exactly what information is being asked.
   - Break the REFERENCE answer (the expected ground-truth answer, never a generated system answer) into minimal, standalone atomic factual claims.
   - Choice of scope: Keep ONLY the atomic claims needed to answer the QUESTION. Omit extraneous details present in the REFERENCE that the QUESTION does not ask for (for example, omit exact calendar days or middle names when the question only asks which event happened first).

2. Strict Closed-World Grounding:
   - Evaluate each claim solely against the provided CHUNKS.
   - Mark `"supported": true` ONLY if the CHUNKS explicitly state the claim or directly and logically imply it.
   - Do NOT use outside, parametric, or world knowledge. If a fact is true in the real world but missing from the CHUNKS, mark `"supported": false`.

3. Logical & Comparison Conclusions:
   - Count a comparison or derived conclusion (such as "so X came first" or "therefore Y is taller") as `"supported": true` whenever all underlying factual premises it rests on are supported by the CHUNKS.

4. Verbatim Evidence Requirement:
   - For each supported claim, copy the exact verbatim supporting substring from the CHUNKS into `"evidence"`.
   - Write `"NONE"` for `"evidence"` if `"supported"` is `false`, or if the claim is a comparison conclusion inferred across multiple supported facts.

---

EXAMPLE 1 (Question-Focused Filtering)
QUESTION: Which vessel discovered the Pelagic Trench, and what depth did its sonar record?
REFERENCE: The research vessel RV Halcyon, captained by Dr. Tomas Vance, discovered the Pelagic Trench and recorded a depth of 8,420 meters.
CHUNKS:
[Chunk 1] During its 2019 survey, the RV Halcyon mapped the previously uncharted Pelagic Trench.
[Chunk 2] Multibeam sonar aboard the ship measured the trench floor at 8,420 meters below sea level.
OUTPUT:
{"claims": [{"claim": "The RV Halcyon discovered the Pelagic Trench.", "supported": true, "evidence": "the RV Halcyon mapped the previously uncharted Pelagic Trench"}, {"claim": "Sonar recorded a depth of 8,420 meters for the Pelagic Trench.", "supported": true, "evidence": "measured the trench floor at 8,420 meters below sea level"}], "reason": "Both facts asked by the question are explicitly supported across Chunks 1 and 2. The captain's name is omitted because the question did not ask for it."}

EXAMPLE 2 (Comparison Conclusion & Omitting Unasked Details)
QUESTION: Which peak is higher, Mount Vespera or Mount Corvin?
REFERENCE: Mount Vespera (elevation 4,310 meters, first climbed in 1904) is higher than Mount Corvin (elevation 3,890 meters, first climbed in 1912).
CHUNKS:
[Chunk 1] Survey markers place Mount Vespera's summit at 4,310 meters.
[Chunk 2] Mount Corvin rises to 3,890 meters in the eastern range.
OUTPUT:
{"claims": [{"claim": "Mount Vespera has an elevation of 4,310 meters.", "supported": true, "evidence": "Mount Vespera's summit at 4,310 meters"}, {"claim": "Mount Corvin has an elevation of 3,890 meters.", "supported": true, "evidence": "Mount Corvin rises to 3,890 meters"}, {"claim": "Mount Vespera is higher than Mount Corvin.", "supported": true, "evidence": "NONE"}], "reason": "The question only asks which peak is higher; both elevations are supported in the chunks, which establishes the comparison. First-climb years are not needed."}

EXAMPLE 3 (Missing Fact in Chunks)
QUESTION: What fuel powers the Solis-4 orbital tug, and where was it assembled?
REFERENCE: The Solis-4 orbital tug runs on xenon propellant and was assembled at the Orbital Yard in Port Meridian.
CHUNKS:
[Chunk 1] Designed for satellite repositioning, the Solis-4 orbital tug uses high-efficiency xenon propellant.
OUTPUT:
{"claims": [{"claim": "The Solis-4 orbital tug runs on xenon propellant.", "supported": true, "evidence": "the Solis-4 orbital tug uses high-efficiency xenon propellant"}, {"claim": "The Solis-4 orbital tug was assembled at the Orbital Yard in Port Meridian.", "supported": false, "evidence": "NONE"}], "reason": "Chunk 1 confirms the xenon propellant, but none of the chunks state where the tug was assembled."}

---

INPUT
QUESTION: {question}
REFERENCE: {reference}
CHUNKS:
{chunks}

Respond with valid JSON only, using this exact schema:
{"claims": [{"claim": "...", "supported": true, "evidence": "exact quote or NONE"}], "reason": "..."} 

"""

recall_llm = None
if ARGS.recall:
    from langchain_openai import ChatOpenAI
    recall_llm = ChatOpenAI(model="gpt-4o", temperature=0, callbacks=[COSTS.handler("recall judge")]).bind(response_format={"type": "json_object"})


def fill(template, **values):
    """Replace {name} placeholders as plain text (so { } in JSON examples need no escaping)."""
    for name, value in values.items():
        template = template.replace("{" + name + "}", str(value))
    return template


def context_recall(question, reference, chunks):
    """Return (score, supported, total, missing_claims, reason).

    The score is computed HERE from the judge's claim list (supported / total),
    not taken from the judge, so the arithmetic can't be wrong.
    Returns score None if the judge's reply can't be read.
    """
    if CONTEXT_RECALL_PROMPT.strip() == "TODO":
        raise NotImplementedError("Write CONTEXT_RECALL_PROMPT in eval/run_eval.py")
    from langchain_core.messages import HumanMessage
    context = "\n\n".join(f"[Chunk {n}]\n{c}" for n, c in enumerate(chunks, 1))
    reply = recall_llm.invoke([HumanMessage(content=fill(
        CONTEXT_RECALL_PROMPT, question=question, reference=reference, chunks=context))]).content
    try:
        data = json.loads(reply)
        claims = [c for c in data.get("claims", []) if isinstance(c, dict)]
    except json.JSONDecodeError:
        return None, 0, 0, "", f"unreadable judge reply: {reply[:150]}"
    if not claims:
        return None, 0, 0, "", "judge returned no claims"
    supported = sum(1 for c in claims if c.get("supported") is True)
    missing = " | ".join(str(c.get("claim", "")) for c in claims if c.get("supported") is not True)
    return supported / len(claims), supported, len(claims), missing, str(data.get("reason", ""))


RERANK_SECONDS = []  # time spent reranking, one entry per question


def retrieve(question):
    vector_docs = chroma_retriever.invoke(question)
    bm25_docs = bm25_retriever.invoke(question)
    hybrid_docs = reciprocal_rank_fusion(vector_docs, bm25_docs, k=K)
    out = {
        "vector": [d.page_content for d in vector_docs][:K],
        "bm25": [d.page_content for d in bm25_docs][:K],
        "hybrid": [d.page_content for d in hybrid_docs][:K],
    }
    if RERANK == "on":
        # Every unique candidate from both retrievers (up to 2 x POOL), in RRF order.
        candidates = reciprocal_rank_fusion(vector_docs, bm25_docs, k=2 * POOL)
        start = time.perf_counter()
        reranked = rerank(question, candidates, top_n=K)
        RERANK_SECONDS.append(time.perf_counter() - start)
        out["candidates"] = [d.page_content for d in candidates]  # the ceiling: is the answer anywhere?
        out["reranked"] = [d.page_content for d in reranked]
    if DECOMPOSE == "on":
        # The fused top 5 across all sub-questions: exactly what the generator would see.
        sub_questions, decomposed = retrieve_decomposed(question, k=K)
        out["decomposed"] = [d.page_content for d in decomposed]
        out["sub_questions"] = sub_questions  # not a chunk list; main() takes it out before scoring
    if HYDE == "on":
        passage, hyde_vector_docs, hyde_docs = retrieve_hyde(question, k=K)
        out["hyde_vector"] = [d.page_content for d in hyde_vector_docs][:K]  # compare with the "vector" row
        out["hyde"] = [d.page_content for d in hyde_docs]                     # what the generator would see
        out["hyde_passage"] = passage  # not a chunk list; main() takes it out before scoring
    return out


def main():
    with open(EVAL_FILE, encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["evidence"].strip()]
    print(f"Run: {RUN_NAME}. Scoring {len(rows)} questions (rows without evidence are skipped)\n")

    results = []
    for r in rows:
        evidence = [normalize(e) for e in r["evidence"].split("|")]
        retrieved = retrieve(r["question"])
        sub_questions = retrieved.pop("sub_questions", None)
        hyde_passage = retrieved.pop("hyde_passage", None)
        row = {"id": r["id"], "category": r["category"]}
        for name, chunks in retrieved.items():
            rank = hit_rank([normalize(c) for c in chunks], evidence)
            row[f"{name}_rank"] = rank if rank else ""
        if sub_questions is not None:
            row["sub_questions"] = " || ".join(sub_questions)
        if hyde_passage is not None:
            row["hyde_passage"] = " ".join(hyde_passage.split())
        if ARGS.recall:
            # Judge the MAIN list: the one the generator would see in this run.
            main_list = next(n for n in ["hyde", "decomposed", "reranked", "hybrid"] if n in retrieved)
            score, sup, total, missing, reason = context_recall(r["question"], r["expected_answer"], retrieved[main_list])
            row["recall_list"] = main_list
            row["recall"] = "" if score is None else round(score, 3)
            row["recall_claims"] = f"{sup}/{total}"
            row["recall_missing"] = missing
            row["recall_reason"] = reason
        results.append(row)
        print(r["id"], {name: row[f"{name}_rank"] or "-" for name in retrieved},
              f"subs={sub_questions}" if sub_questions is not None else "")

    names = [n for n in ["vector", "bm25", "hybrid", "reranked", "decomposed", "hyde_vector", "hyde"] if f"{n}_rank" in results[0]]
    print(f"\n{'retriever':<12}{'hit@' + str(K):<8}MRR")
    for name in names:
        ranks = [row[f"{name}_rank"] for row in results]
        hit = sum(1 for x in ranks if x) / len(ranks)
        mrr = sum(1 / x for x in ranks if x) / len(ranks)
        print(f"{name:<12}{hit:<8.2f}{mrr:.2f}")

    if "candidates_rank" in results[0]:
        found = sum(1 for row in results if row["candidates_rank"]) / len(results)
        print(f"\nceiling: answer anywhere in the candidates (up to {2 * POOL}): {found:.2f}")
        print(f"rerank time: {sum(RERANK_SECONDS) / len(RERANK_SECONDS):.2f} s per question on average")

    # hit@K per category, to see WHICH kinds of questions moved
    best = next(n for n in ["hyde", "decomposed", "reranked", "hybrid"] if f"{n}_rank" in results[0])
    print(f"\n{best} hit@{K} by category")
    categories = sorted({row["category"] for row in results})
    for cat in categories:
        cat_rows = [row for row in results if row["category"] == cat]
        hit = sum(1 for row in cat_rows if row[f"{best}_rank"]) / len(cat_rows)
        print(f"  {cat:<15}{len(cat_rows):>3}  {hit:.2f}")

    if ARGS.recall:
        judged = [row for row in results if row["recall"] != ""]
        errors = [row["id"] for row in results if row["recall"] == ""]
        mean = sum(row["recall"] for row in judged) / len(judged) if judged else 0
        full = sum(1 for row in judged if row["recall"] == 1) / len(judged) if judged else 0
        print(f"\nLLM context recall on '{best}' ({len(judged)} judged)")
        print(f"  mean recall {mean:.2f}   full recall (all claims supported) {full:.2f}   vs {best} hit@{K} "
              f"{sum(1 for row in results if row[f'{best}_rank']) / len(results):.2f}")
        if errors:
            print(f"  judge errors (check by hand): {errors}")
        print("  by category")
        for cat in categories:
            cat_rows = [row for row in judged if row["category"] == cat]
            if cat_rows:
                print(f"    {cat:<15}{len(cat_rows):>3}  {sum(row['recall'] for row in cat_rows) / len(cat_rows):.2f}")
        # Disagreements are where one of the two metrics is wrong: review each by hand.
        hit_low = [row["id"] for row in judged if row[f"{best}_rank"] and row["recall"] < 1]
        miss_full = [row["id"] for row in judged if not row[f"{best}_rank"] and row["recall"] == 1]
        print(f"  DISAGREE  phrase found but recall < 1: {hit_low}")
        print(f"  DISAGREE  phrase missing but recall = 1: {miss_full}")

    os.makedirs("eval/results", exist_ok=True)
    out = f"eval/results/{datetime.datetime.now().strftime('%Y-%m-%d_%H%M')}_{RUN_NAME}.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)
    print(f"\nPer-question ranks saved to {out}")
    COSTS.report(f"run_eval {RUN_NAME}")
    COSTS.save(f"run_eval {RUN_NAME}")


if __name__ == "__main__":
    main()
