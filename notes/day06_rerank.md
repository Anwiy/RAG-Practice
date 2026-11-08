# Questions missed by every setup :
q23: Looking at the financial data provided, by how much did Google’s net income increase from 2013 to 2014? 
q33: Where did Nvidia’s founders meet to start the company?
q39: How much did Tesla raise in its Series A, and how much came from Elon Musk?
q40: When did SpaceX first reach orbit, and after how many failures?
q41: Did Elon Musk found Tesla?
q43: Which companies in these documents are headquartered in Texas?
q44: Which was founded first, Microsoft or Nvidia?


# Initial Questions
1. How many will reranking fix? 
maybe only 1 to 4 questions max, because q33 is a simple question, it'll be easy to fix. q23, q39, q40 are scrambled sentences, maybe reranking can help but we'll see. and for q41, q43, and q44, its a whole different problem which is multi doc query. 
2. Will MRR go up more than hit@5, or less?
it'll go up, cus i think it'll help the other questions aswell.


# Results (Nov 8)

Reranker: `cross-encoder/ms-marco-MiniLM-L-6-v2`. Settings: clean, simple tokenizer, threshold 0.5. 41 questions (1 question = 0.024).

| run | hit@5 | MRR | rank-1 hits | ceiling (answer anywhere in candidates) | rerank time / question |
|---|---|---|---|---|---|
| Day 5 winner (hybrid, pool 5) | 0.83 | 0.72 | 26 | n/a | none |
| hybrid, pool 10 | 0.83 | 0.70 | 25 | 0.83 (up to 20 candidates) | n/a |
| **hybrid + rerank, pool 10** | 0.83 | **0.74** | **27** | 0.83 | _fill in_ |
| hybrid, pool 20 | 0.83 | 0.70 | 25 | 0.90 (up to 40 candidates) | n/a |
| **hybrid + rerank, pool 20** | **0.85** | **0.74** | **27** | 0.90 | _fill in_ |

## What I found

1. **Reranking mostly improved ORDER, not coverage.** Same pool, reranked vs not: MRR 0.70 -> 0.74, hit@5 +0.00 (pool 10) / +0.02 (pool 20).
   It moved 9 questions up (q07, q11, q22, q32, q34, q37, q38, q40, q45) and 3 down (q14, q35, q48: "Who founded Nvidia?" fell from 1 to 3).
   The small model is better than RRF on average, not on every question.
2. **The ceiling explains everything.** With pool 10, every answer found in the 20 candidates was ALREADY in the top 5,
   so the reranker had nothing to rescue and could only reorder. Pool 20 raised the ceiling to 0.90.
3. **First messy question fixed: q40 (SpaceX first orbit).** It sat at candidate 7, invisible to plain hybrid.
   The cross-encoder read it together with the question and lifted it to rank 3. That is retrieve-wide, then rerank, working as intended.
4. **q41 and q44 were in the pool but still missed.** Both evidence phrases only appear by candidate 23 / 26,
   and the reranker scores each chunk on its own, so it keeps the chunks that best answer the WHOLE question and drops the second half.
   Two-passage and cross-document questions need one search per sub-question (Week 2, query decomposition).
5. **Never in the top 40 at all:** q23 (table), q33 (Denny's), q39 (Tesla Series A), q43 (Texas). No ranking change can fix these:
   dirty source text (q39, q23), eval evidence too strict (q33), and one search for two companies (q43).
6. **Gain vs Day 5 winner is small:** +0.02 hit@5, +0.02 MRR, inside the 0.05 noise rule. Its value today is the diagnosis above.

## Prediction check
- "1 to 4 fixed": **1 fixed (q40)**, inside the range. q33 was not easy after all: it never reached the candidates, so reranking could not touch it.
  You were right that q41/q43/q44 are a different problem.
- "MRR goes up more than hit@5": **right.** Within the same pool, MRR +0.04 vs hit@5 +0.00 / +0.02.

## Decision
Keep reranking as an option (pool 20). Turn it on in the chat only if the rerank time per question is acceptable (aim: under ~1 s).
