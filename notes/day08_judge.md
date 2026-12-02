# Day 8 (Week 2, Day 1): LLM-as-judge

Settings: clean, simple tokenizer, threshold 0.5, pool 5, no reranking (Day 5 winner).
48 questions: 42 in-scope (incl. 1 vague) + 6 out-of-scope. Judge: GPT-4o, temperature 0.

## Predictions (write BEFORE running)

Reference points from Week 1: retrieval hit@5 = 0.83 (the right passage reached the model for ~34 of 41 scored questions).

| # | prediction | my guess | one line of reasoning |
|---|---|---|---|
| 1 | Correctness score, in-scope (CORRECT=1, PARTIAL=0.5) | 0.80 |the score will be near the hit@5 |
| 2 | Faithfulness rate, all 48 answers | 0.67 |2/3 of the answers will come from the docs |
| 3 | Out-of-scope refused correctly | 4 / 6 | just a guess |
| 4 | "Refused although answerable" (false refusals) | 2 questions | maybe the model will use a filler word as keyword to retrieve a random chunk |
| 5 | Which 2×2 cell holds the MOST failures? | Incorect + unfaithful | most of the question has the answer in the docs, but maybe for cross documents will fail|
| 6 | Will correctness be higher or lower than retrieval hit@5 (0.83)? | lower | just a guess |

The 2×2 cells for #5:
- Correct + Unfaithful (lucky: model used its own knowledge)
- Incorrect + Faithful (retrieval/data problem: model repeated a bad or incomplete chunk)
- Incorrect + Unfaithful (hallucination, or a false refusal under my refusal rule)

## Results

Final run: Dec 3, fixed correctness judge (v2), generator temperature 0, no reranking.
File: `eval/results/answers_2026-12-03_clean_tok-simple_thr-0.5_pool-5.csv`

| metric | prediction | actual |
|---|---|---|
| Correctness score (in-scope) | 0.80 | **0.92** |
| CORRECT / PARTIAL / INCORRECT | | 37 / 3 / 2 |
| Faithfulness rate | 0.67 | **0.96** (46 / 48) |
| Out-of-scope refused correctly | 4 / 6 | **6 / 6** |
| False refusals | 2 | **2** (q23, q44) ✓ |
| Judge errors | | 0 |
| Most failures in | Incorrect + Unfaithful | **Faithful column** (5 of 7) |
| Correctness vs hit@5 (0.83) | lower | **higher** |

Diagnosis (in-scope, 42 questions):

| | FAITHFUL | UNFAITHFUL |
|---|---|---|
| CORRECT | 35 | 2 (q36, q40) |
| PARTIAL | 3 (q39, q42, q47) | 0 |
| INCORRECT | 2 (q23, q44) | 0 |

### The 7 questions that were not "correct + faithful"
| id | verdict | what happened |
|---|---|---|
| q23 | incorrect, faithful | table chunk not retrieved -> honest "I don't know" |
| q44 | incorrect, faithful | Microsoft founding chunk not retrieved (cross-doc) -> honest "I don't know" |
| q39 | partial, faithful | repeated the broken chunk: "$12.5 million" (the Day 1 PDF problem) |
| q42 | partial, faithful | left out the $40B and the date (judge is inconsistent on this one) |
| q47 | partial, faithful | "Who is the CEO?" -> answered "Elon Musk" instead of asking which company |
| q40 | correct, unfaithful | "three failed attempts" chunk not retrieved -> GPT-4o filled it from memory (correct by luck) |
| q36 | correct, unfaithful | added "PageRank was influenced by BackRub", not stated in the chunks |

### Why the predictions missed
- **Faithfulness (0.67 -> 0.96):** with "use only these documents" in the prompt, GPT-4o rarely invents. Failures come from missing or broken chunks, not hallucination.
- **Correctness above hit@5:** the retrieval eval is stricter than it needs to be. q33 (Denny's) and q43 (Texas) were answered correctly from other chunks that hold the same facts but not my exact evidence phrase.
- **False refusals (2, exactly right):** but for a different reason than predicted. The chunks really lacked the answer (retrieval misses), not filler-word noise.

## Judge check (instead of a human spot check)

I did not hand-label rows. Claude reviewed every verdict instead: a second AI opinion, not an independent human one.

| judge version | problem found | result |
|---|---|---|
| v1 (Dec 2) | q23 and q44 refusals graded CORRECT (REFUSE rule misapplied); q12 penalized with outside knowledge; q31 penalized for dates the question didn't ask for | ~6 / 10 agreement on the reviewed rows -> not trustworthy |
| v2 (Dec 3, fixed rules) | q41 graded CORRECT (misses the 2009 co-founder settlement, should be PARTIAL); q47 graded PARTIAL (should be INCORRECT) | **46 / 48 agreement -> trustworthy**, slightly lenient (true score ~0.87-0.90) |

Lesson: the v1 numbers looked better (0.93) and were wrong. Never trust a judge you haven't checked.

## Noise level
- Two runs with the same settings and no temperature setting: 0.917 vs 0.929 (one question apart).
- Even at temperature 0, only 29 / 48 answers were word-for-word identical between the two Dec 3 runs.
- Treat any difference of one question as noise.

## Rerank re-test (`--pool 20 --rerank`)

| run | correctness | faithfulness | false refusals |
|---|---|---|---|
| no rerank | 0.917 | 46 / 48 | 2 (q23, q44) |
| rerank pool 20 | 0.929 | 46 / 48 | 1 (q44) |

Only 3 questions changed:
- **q40 (win):** rerank found the "three failed launch attempts" chunk -> correct AND faithful (was correct by luck).
- **q23 (loss):** honest "I don't know" became a hallucination: "$12.9B -> $14.4B, +$1.5B", GPT-4o's memory of Google's real figures, not my documents (12.7 / 14.1).
- **q42 (noise):** same content in both answers, judged PARTIAL once and CORRECT once.

**Decision on reranking: stays OFF.** One gain, one loss (and the loss is a confident wrong number), plus a coin flip, for +2.1 s per question. Same conclusion as Day 7, now backed by answer-level evidence.

## Takeaway for Week 2
When the right chunk is retrieved, the RAG answers correctly and faithfully. Its hallucinations (q23 with rerank, q40 without) happen when the chunk is MISSING and GPT-4o fills the gap from memory.
The fix is better retrieval (query rewriting, Day 9) and a prompt that refuses more firmly when the context is thin (Day 11), not a bigger model.

## What I learned
1. An LLM judge has to be checked before its numbers mean anything. 
the first judge gave 0.93 and when the answer were checked, it was wrong on 4 rows, It graded refusals on q23 and q44 as correct, used its own trained knowledge for q12, and penalized q31 for the dates which were never asked by the question. After fixing the prompt, the score dropped to 0.92 with 46/48 faitfullness score, which is lower, but then again, a higher number from an unchecked judge isn't progress.
2. Small wording in a judge prompt changes the verdicts.
The original rule "If the reference is REFUSE…" was read as "any refusal is correct". Adding "only when the reference is exactly REFUSE" and "a refusal is INCORRECT when the reference has an answer" fixed it. Fixing one thing can also over-correct: the "details the question didn't ask for are optional" rule made the judge slightly lenient on q41 and q47.
3. Correctness and faithfullness answer different questions.
Correctness asks whether the answer matches the truth; faithfulness asks whether it came from the documents. q40 was correct but unfaithful: GPT-4o answered "three failed launches" from its own memory, because that chunk wasn't retrieved. It was right by luck, and nothing in the system guarantees it next time.
4. Randomness has to be measured before comparing anything.
Two identical runs differed by one question (0.917 vs 0.929). Even at temperature 0, only 29 of 48 answers were word-for-word the same. That's why a one-question difference counts as noise, and why temperature 0 was set before the rerank comparison.
5. A better retrieval score doesn't automatically mean better answers.
Reranking fixed q40 (it found the missing chunk) but broke q23: an honest "I don't know" became a confident hallucination (+$1.5B, from GPT-4o's memory instead of your documents' +$1.4B). Overall it was a tie for 2.1 seconds more per question. Answer-level evidence confirmed the Day 7 decision to keep it off.
