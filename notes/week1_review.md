# Week 1 review: making the RAG measurably better

Eval set: 48 questions, 41 scored on retrieval (7 are out-of-scope or vague). 1 question = 0.024.
Metric: does the passage that answers the question appear in the top 5 chunks (hit@5), and how high (MRR)?

## Results: one change at a time

| step | change | hit@5 | MRR | answer at rank 1 | what it fixed |
|---|---|---|---|---|---|
| Day 3 | baseline: character splitter 800/0, raw docs, `text.split()` BM25 | 0.78 | 0.60 | 21 / 41 | |
| Day 4 | recursive splitter 800/150 + removed Notes/References | 0.80 | 0.66 | 24 / 41 | q42 (Nvidia/Arm); right chunks ranked higher; vector DB 35 MB -> 9 MB |
| Day 5 | BM25 tokenizer: lowercase + strip punctuation | 0.83 | 0.72 | 26 / 41 | q45 (first cross-doc hit); BM25 alone 0.59 -> 0.76 |
| Day 6 | pool 20 candidates + cross-encoder rerank | **0.85** | **0.74** | **27 / 41** | q40 (first messy fix: rescued from candidate 7) |

**Total: hit@5 +0.07, MRR +0.14, answers at rank 1: 21 -> 27. Gained q40, q42, q45. Lost nothing.**

### By question type (hit@5)

| category | n | Day 3 | Day 4 | Day 5 | Day 6 |
|---|---|---|---|---|---|
| simple | 23 | 22 | 22 | 22 | 22 |
| hard | 5 | 4 | 4 | 4 | 4 |
| keyword | 2 | 2 | 2 | 2 | 2 |
| messy | 3 | 1 | 1 | 1 | **2** |
| multi_passage | 2 | 0 | **1** | 1 | 1 |
| cross_doc | 3 | 0 | 0 | **1** | 1 |
| number / table / paraphrase | 3 | 3 | 3 | 3 | 3 |

### Experiments that did NOT win (also results)
- Chunk size 400: best ranking (27 at rank 1) but lost 2 questions; size 1200: found the table question but ranked worse. 800 stayed.
- Removing the 0.5 vector threshold: no gain on in-scope questions, cost one cross-doc hit. Kept (needed for "I don't know").
- Pool 10 without reranking: nothing gained; pool 10 with reranking: ceiling = what we already had, so only reordering.

## Still failing (6)
| id | type | why | fix planned |
|---|---|---|---|
| q41 | multi_passage | two passages far apart; reranker keeps only the best half | Week 2: query decomposition |
| q43, q44 | cross_doc | one search, two companies | Week 2: query decomposition + metadata filter |
| q39 | messy | PDF split the sentence and mixed in sidebar text | cleaner source text |
| q23 | hard (table) | table rows separated from their header | cleaner source text / bigger chunks for tables |
| q33 | simple | three chunks mention Denny's; evidence pinned to one | allow alternative evidence in the eval |

## What I learned
1. Biggest single lesson: the biggest single lesson is that poor results doesn't always come from the model itself, it might come from the data or the retriever itself. cleaning the data and adding BM25 Tokenizer took MRR from 0.60 to 0.72, while adding reranking only added 0.02.
2. Something that surprised me: i expected cleaning the data and using BM25 tokenizer would improve the MRR by a good margin, but i didn't expect the Reranking only improved the MRR by 0.02. thinking about it, it kinda made sense because reranking only touches the top 5 chunk, so from the start, what it touches were only a small set of chunk, and reranking doesn't always improve it. that's why the gain from Reranking is small.   
3. A mistake I made and what it taught me: blindly trusting the result of the generation. it taught me that to get better and more accurate answers, you can't always trust the first answer the RAG system gave you. for example, Day 1's Tesla answer that were confidently wrong ("$12.5 million"), and Day 4's identical recursive/clean results that exposed the regex bug. from what i learned, identical results are a red flag. 
4. Where my predictions were most wrong, and why: i thought reranking would fix all the missed questions, but it's actually only fix 1 question and the other still need work.a reranker can only reorder its candidates. Four of the questions were never in the top 40 at all.
5. If I rebuilt this RAG from scratch tomorrow, the first thing I would do differently: building the eval set from the start and look at the data. only apply techniques that the result supports.

## Catch-up
- [ ] Day 6: run `python eval/run_eval.py --pool 20 --rerank` once more and fill in the rerank time per question in `day06_rerank.md`
- [ ] Decide: turn reranking on in the chat (`RAG.py`)? No, the trade-offs are not worth it. adding 2 seconds per question is not worth only gaining 0.02 MRR. 
