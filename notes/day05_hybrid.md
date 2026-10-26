# Day 5: Fixing hybrid search (BM25 tokenizer, threshold, candidate pool)

All runs: `clean` setup (recursive 800/150, references removed), k=5, 41 scored questions (1 question = 0.024).

## Results

| # | run | tokenizer | threshold | pool | vector hit@5 / MRR | bm25 hit@5 / MRR | hybrid hit@5 | hybrid MRR | cross_doc |
|---|---|---|---|---|---|---|---|---|---|
| 0 | sanity check | default | 0.5 | 5 | 0.80 / 0.64 | 0.59 / 0.47 | 0.80 | 0.66 | 0/3 |
| 1 | **tokenizer fix** | **simple** | 0.5 | 5 | 0.80 / 0.64 | **0.76 / 0.63** | **0.83** | **0.72** | **1/3** |
| 2 | no threshold | simple | none | 5 | 0.80 / 0.64 | 0.76 / 0.63 | 0.80 | 0.71 | 0/3 |
| 3 | bigger pool | simple | none | 10 | 0.80 / 0.64 | 0.76 / 0.63 | 0.80 | 0.70 | 0/3 |

## What I found

1. **The tokenizer fix was the biggest single improvement so far.** BM25 hit@5 0.59 -> 0.76, MRR 0.47 -> 0.63.
   With `text.split()`, "Nvidia?" and "BackRub?" matched nothing, so BM25 searched on filler words like "was".
   BM25 now finds q19, q31, q32, q35, q36, q42, q45 and q48, which it missed before.
2. **Hybrid finally beats vector alone:** 0.83 vs 0.80 hit@5, MRR 0.72 vs 0.64. Before the fix BM25 was mostly
   noise, so RRF gave junk an equal vote. Fix the weaker retriever and fusion starts to pay off.
3. **First cross_doc hit ever (q45, LinkedIn vs Motorola Mobility).** BM25 matched the exact names. Only 1 of 3, and only at rank 5.
4. **Removing the 0.5 threshold did not help vector at all** (0.80 / 0.64 either way). After cleaning, vector search
   rarely came back empty, so the threshold was no longer cutting good results. It even cost hybrid q45: with the
   threshold, weak vector chunks were filtered out, leaving room for BM25's rank-4 chunk. Without it, 5 weak vector
   chunks took the slots. One question, so treat it as a hint, not proof. Keep the threshold: its real job
   (saying "I don't know" for out-of-scope questions) is tested in Week 2.
5. **A bigger candidate pool (10) changed nothing useful.** Two questions moved down a rank (q22, q37), nothing was gained.
   RRF still keeps only the top 5, and cross_doc needs a different query per company, not more candidates for one query.

**Winner: run 1, `clean` + simple tokenizer + threshold 0.5 + pool 5. Hybrid 0.83 / 0.72.**

## Progress so far (hybrid)

| day | change | hit@5 | MRR |
|---|---|---|---|
| 3 | baseline | 0.78 | 0.60 |
| 4 | recursive 800/150 + removed references | 0.80 | 0.66 |
| 5 | BM25 tokenizer fix | **0.83** | **0.72** |

Still missed by everything: q23 (table), q33 (Denny's), q39 + q40 (messy), q41 (multi_passage), q43 + q44 (cross_doc).

## Next
- [ ] Make the winning settings the defaults (code change, needs approval)
- [ ] Day 6: rerank a larger candidate list with a cross-encoder
