"""Retrieval eval (Day 3, extended on Day 5).

Scores vector, BM25 and hybrid retrieval against eval/eval_set.csv and reports
hit@5 and MRR for each. It makes NO LLM calls: this measures retrieval only.

Run from the project folder:
    python eval/run_eval.py                          # clean setup, default settings
    python eval/run_eval.py baseline                 # any setup name from chunking.py
    python eval/run_eval.py clean --tokenizer simple # BM25 with bm25_tokenize()
    python eval/run_eval.py clean --threshold none   # vector search without the 0.5 cut-off
    python eval/run_eval.py clean --pool 10          # each retriever passes 10 candidates to RRF
    python eval/run_eval.py --pool 10 --rerank       # rerank the fused candidates (Day 6)
"""
import argparse
import csv
import datetime
import os
import re
import sys
import time

# Let this script import RAG.py, which lives one folder up.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Pick all settings BEFORE importing RAG, because RAG reads them on import.
parser = argparse.ArgumentParser()
parser.add_argument("setup", nargs="?", default="clean", help="chunking setup from chunking.py")
parser.add_argument("--tokenizer", default="simple", choices=["default", "simple"], help="BM25 tokenizer")
parser.add_argument("--threshold", default="0.5", help='vector similarity cut-off, or "none"')
parser.add_argument("--pool", type=int, default=5, help="candidates each retriever passes to RRF")
parser.add_argument("--rerank", action="store_true", help="rerank the fused candidates with a cross-encoder")
ARGS = parser.parse_args()

SETUP = ARGS.setup
os.environ["RAG_SETUP"] = SETUP
os.environ["RAG_BM25_TOKENIZER"] = ARGS.tokenizer
os.environ["RAG_THRESHOLD"] = ARGS.threshold
os.environ["RAG_POOL"] = str(ARGS.pool)
os.environ["RAG_RERANK"] = "on" if ARGS.rerank else "off"
RUN_NAME = f"{SETUP}_tok-{ARGS.tokenizer}_thr-{ARGS.threshold}_pool-{ARGS.pool}" + ("_rerank" if ARGS.rerank else "")
from RAG import chroma_retriever, bm25_retriever, reciprocal_rank_fusion, rerank, RERANK, POOL  # noqa: E402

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
    return out


def main():
    with open(EVAL_FILE, encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["evidence"].strip()]
    print(f"Run: {RUN_NAME}. Scoring {len(rows)} questions (rows without evidence are skipped)\n")

    results = []
    for r in rows:
        evidence = [normalize(e) for e in r["evidence"].split("|")]
        retrieved = retrieve(r["question"])
        row = {"id": r["id"], "category": r["category"]}
        for name, chunks in retrieved.items():
            rank = hit_rank([normalize(c) for c in chunks], evidence)
            row[f"{name}_rank"] = rank if rank else ""
        results.append(row)
        print(r["id"], {name: row[f"{name}_rank"] or "-" for name in retrieved})

    names = [n for n in ["vector", "bm25", "hybrid", "reranked"] if f"{n}_rank" in results[0]]
    print(f"\n{'retriever':<10}{'hit@' + str(K):<8}MRR")
    for name in names:
        ranks = [row[f"{name}_rank"] for row in results]
        hit = sum(1 for x in ranks if x) / len(ranks)
        mrr = sum(1 / x for x in ranks if x) / len(ranks)
        print(f"{name:<10}{hit:<8.2f}{mrr:.2f}")

    if "candidates_rank" in results[0]:
        found = sum(1 for row in results if row["candidates_rank"]) / len(results)
        print(f"\nceiling: answer anywhere in the candidates (up to {2 * POOL}): {found:.2f}")
        print(f"rerank time: {sum(RERANK_SECONDS) / len(RERANK_SECONDS):.2f} s per question on average")

    # hit@K per category, to see WHICH kinds of questions moved
    best = "reranked" if "reranked_rank" in results[0] else "hybrid"
    print(f"\n{best} hit@{K} by category")
    categories = sorted({row["category"] for row in results})
    for cat in categories:
        cat_rows = [row for row in results if row["category"] == cat]
        hit = sum(1 for row in cat_rows if row[f"{best}_rank"]) / len(cat_rows)
        print(f"  {cat:<15}{len(cat_rows):>3}  {hit:.2f}")

    os.makedirs("eval/results", exist_ok=True)
    out = f"eval/results/{datetime.date.today()}_{RUN_NAME}.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)
    print(f"\nPer-question ranks saved to {out}")


if __name__ == "__main__":
    main()
