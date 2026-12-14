PREDICTION:
1. what mean recall will hybrid get (hit@5 is 0.83)? Higher or lower, and why? Which questions will disagree with hit@5?
= lower, because now each answer will be tested and checked with breaking down the claims into atomic claims, so if there's an answer that get flagged as accurate in the previous runs, now the same answer will be checked more thoroughly. so if there's an answer that only have partial chunks, it'll be scored more harshly. questions that will disagree with hit@5 are questions with partial retrieval, chunk boundary split, redundant or unlabeled source, and incidental mention.
2. will BM25 recover (it was 0.73 with headers, 0.76 without)? Will the vector gain survive? What will ingestion cost?
= yes, it will recover, because now every chunk has more context in its header rathen than only the company name in it. yes, the vector gain will survive. and my prediction is that ingestion will cost around $0.10.
3. Correctness and faithfulness compared with 0.93 / 0.98: up, down or the same, and why? 
= up, because now each question, will be cited, and each chunk cited have their own context model picks it and generate an answer to the question.
4. Which question(s) will end up uncited or cited wrongly?
= q38.

---

# Day 10 (Week 2, Day 3): Metadata, Contextual Retrieval and citations (2026-12-14)

Settings for every run: simple BM25 tokenizer, threshold 0.5, pool 5, generator gpt-4o (temperature 0). Rerank / decomposition / HyDE off.
Baselines: retrieval hybrid 0.83 / 0.72 (Day 5), answers 0.917, faithful 46/48 (Day 8).

## Goal
Answers cite their sources, and at least one technique from outside sources (Anthropic Contextual Retrieval, RAG_Techniques, RAGAS) is tried and measured.
**Result: met.** Citations work (100% format compliance), and Contextual Retrieval gave the best retrieval of the project. New default: `clean_context`.

## Step 1: LLM context recall (`--recall`, RAGAS-style, question-focused)
The judge (gpt-4o, JSON) splits the expected answer into claims and checks each against the top 5 chunks. Score = supported / total, computed in code.

| setup | hybrid hit@5 / MRR | recall mean | full recall |
|---|---|---|---|
| clean | 0.83 / 0.72 | 0.89 | 0.85 |

Disagreements with hit@5, all checked against the docs; the recall judge was right every time:
- **q33:** phrase missing, recall 1.0. The Denny's fact is also in the plaque chunk (Nvidia.txt l.408).
- **q43:** phrase missing, recall 1.0. The Facilities chunk (SpaceX.txt l.744) answers it, so q43 was never a retrieval failure.
- **q36:** phrase found, recall 0.5. A photo caption splits "originally nicknamed" from "BackRub" (Google.txt l.134–137).

**Decision:** context recall becomes the main retrieval-quality metric; hit@5 / MRR stay as the free quick check.

## Step 2: RRF keeps metadata
`reciprocal_rank_fusion()` now returns the original Document objects, so `metadata["source"]` survives. Same scores (0.83 / 0.72); q44 sources checked: Nvidia ×4, Google ×1.

## Step 3: contextual chunk headers (`clean_header`)
Every chunk starts with `Document: <Company> (Wikipedia article)`.

| setup | vector | BM25 | hybrid | recall (full) |
|---|---|---|---|---|
| clean | 0.80 / 0.64 | 0.76 / 0.63 | 0.83 / 0.72 | 0.89 (0.85) |
| clean_header | **0.85** / 0.68 | 0.73 / 0.64 | 0.80 / 0.72 | 0.91 (0.85) |

Gains q23 (0 → 1.0), q40 (0.5 → 1.0); losses q32 (1.0 → 0.5), q45 (1.0 → 0.33).
**Why:** a header helps embeddings, but the same company name in hundreds of chunks makes that word common, so BM25 loses rarity. **Kept off.**

## Step 4: Anthropic Contextual Retrieval (`clean_context`)
gpt-4o-mini writes 1–2 sentences per chunk from a ~3,000-char window around it (learner's `CONTEXT_PROMPT`), and prepends them to the chunk. Contexts are cached in `db/contexts_clean_context.json`: 658 contexts, about 370 chars each.

| setup | vector | BM25 | hybrid | recall (full) |
|---|---|---|---|---|
| clean | 0.80 / 0.64 | 0.76 / 0.63 | 0.83 / 0.72 | 0.89 (0.85) |
| clean_header | 0.85 / 0.68 | 0.73 / 0.64 | 0.80 / 0.72 | 0.91 (0.85) |
| **clean_context** | 0.83 / 0.68 | **0.83 / 0.68** | **0.88 / 0.72** | **0.94 (0.90)** |

Per question (hybrid rank / recall):
| id | clean | header | context | why |
|---|---|---|---|---|
| q23 | - / 0 | 5 / 1.0 | **2 / 1.0** | context explains what the table rows are |
| q32 | 2 / 1.0 | - / 0.5 | 2 / 1.0 | header loss undone |
| q33 | - / 1.0 | - / 1.0 | **2 / 1.0** | hit@5 now finds it too |
| q36 | 1 / 0.5 | 1 / 0.5 | **1 / 1.0** | context restored "original name of the search engine" |
| q39 | - / 0 | - / 0 | - / **0.5** | "Series A funding round in which Elon Musk invested $6.5 million" |
| q45 | 5 / 1.0 | - / 0.33 | 3 / 1.0 | header loss undone |
| q40 | 0.5 | 1.0 | 0.5 | |
| q44 | 0 | 0.5 (judge noise) | 0 | still one search for two companies |

**Why it beat the header:** each context adds words specific to its chunk ("Series A funding", "net income"), which BM25 rewards, instead of one name repeated everywhere. No question lost recall. Still below 1: q39 0.5, q40 0.5, q41 0.67, q44 0.

### Answer eval
| run | correctness | C / P / I | faithful | false refusals |
|---|---|---|---|---|
| Day 8 `clean` | 0.917 | 37 / 3 / 2 | 46/48 | q23, q44 |
| `clean_context` | 0.93 | 38 / 2 / 2 | 47/48 | q44 |

- **q23:** INCORRECT → **CORRECT**, "$12.7B → $14.1B = +$1.4B".
- **q42:** PARTIAL → CORRECT.
- **q36:** UNFAITHFUL → FAITHFUL.
- **q38:** CORRECT → **INCORRECT**, "August 10, 2015".

**q38 investigation.** Google.txt l.294–299 says "On August 10, 2015, Google *announced plans* to reorganize … *Upon completion* … Pichai became CEO". The correct "October 24" is only in the garbled infobox (l.25 "appointed CEO of Google on October 24, Nasdaq: GOOG"). The context for that History chunk condensed this to "reorganization into Alphabet Inc. on August 10, 2015 … with Sundar Pichai taking over as CEO". It dropped the qualifiers, and the chunk now beats the infobox. The infobox context mentions the appointment without a date.
**Lesson:** a generated context can strip hedging words and give a chunk more authority than its source text. This is the known risk of Contextual Retrieval.

**Decision:** `clean_context` becomes the default (chat and both evals). q38 is logged as a known risk.

## Step 5: citations
- Chunks are sent as `[n] (File.txt)`, and the learner's `CITATION_RULES` (6 rules) are added to the prompt.
- The chat prints a Sources list of the cited chunks.
- The answer eval adds a free check: `citations` and `bad_citations` columns, uncited answers and invalid numbers.

| run | correctness | C / P / I | faithful | false refusals | uncited | invalid |
|---|---|---|---|---|---|---|
| clean_context | 0.93 | 38 / 2 / 2 | 47/48 | q44 | | |
| + citations | 0.94 | 38 / 3 / 1 | 46/48 | none | 0 | 0 |

- **Format:** 100% followed. 42 in-scope answers cited (1 number: 30, 2: 9, 3: 2, 4: 1); the 6 out-of-scope refusals were uncited, as the rules say.
- **q38** cites [1][3]. Those citations are *correct*: the chunks do say August 10. A correct citation can back a wrong claim.
- **q44:** INCORRECT → CORRECT but **UNFAITHFUL**. "The documents do not provide the founding date of Microsoft, but it is known that Microsoft was founded in 1975." This is model memory, and it's the only sentence with **no citation**. The correctness judge rewarded it; the faithfulness judge caught it.
- **q40:** CORRECT / UNFAITHFUL, as before. "After three previous failures [5]": [5] doesn't contain that fact.
- **q42:** CORRECT → PARTIAL, judge noise (almost the same answer).
- **Real correctness ≈ unchanged.** The +0.5 comes from q44's memory answer.

**Decision:** citations stay on (+$0.02 per 48 questions). Model memory leaking into answers (q23 on Day 8 with rerank, q40, q44) is the Day 11 topic.

## Costs (first day tracked, `logs/costs.jsonl`)
| run | calls | US$ |
|---|---|---|
| ingestion `clean_context` (gpt-4o-mini contexts + embeddings) | 658 + 1 | 0.124 |
| `run_eval.py clean_context --recall` (gpt-4o judge) | 41 | 0.274 |
| `run_answer_eval.py clean_context` | 48 + 96 | 0.525 |
| `run_answer_eval.py` with citations | 48 + 96 | 0.547 |
| **total tracked** | | **1.47** |

Measuring costs about 4× more than the improvement itself. The contexts are a one-time $0.12, read from the cache for free afterwards.

## Prediction check
| # | prediction | actual | |
|---|---|---|---|
| 1 | recall lower than hit@5 (claim-level checking is harsher); disagreements from partial retrieval, chunk splits, unlabeled sources, incidental mentions | recall **0.89 > 0.83** | direction ✗. The categories were ✓ (q36 chunk split, q33/q43 other sources). Recall gives credit wherever the fact appears, so it was more generous than one pinned phrase. |
| 2 | BM25 recovers (chunk-specific context, not just the company name); vector gain survives; ingestion ≈ $0.10 | BM25 0.76 → **0.83**; vector 0.83 (header 0.85); **$0.124** | ✓ ✓(partly) ✓, closer than the mentor's $0.15 |
| 3 | correctness and faithfulness go up, because each cited chunk has its own context | 0.93 → 0.94 (via q44 memory), faithful 0.98 → **0.96** | ✗. Citations change how the answer is written, not what is retrieved. |
| 4 | q38 uncited or wrongly cited | q38 cited correctly (wrong claim, correct source); real problems q44 (uncited memory sentence) and q40 | partly |

## Open for Day 11
- Stop answers from model memory: q44 "it is known that…", q40 "three failures". Candidate: a free sentence-level check for sentences with no citation.
- q38: context prompt could keep qualifiers ("announced", "upon completion"), or contexts could be used for search only and not shown to the generator.
- q47: ask which company.
- q44 retrieval (recall 0): decomposition + contexts together, or per-sub-question slots.

## What I learned (write this in your own words)
Today I learned a lot about what actually moves the needle in a RAG pipeline, and where metrics can fool you. Context recall gives a much better picture than hit@5 because it checks whether every needed fact shows up anywhere in the retrieved chunks, which actually pushed my recall higher than hit@5 (0.89 vs. 0.83) instead of lower like I expected. I also realized you can't just look at judge scores; when correctness and faithfulness disagree, reading their reasoning shows what really went wrong.

On the retrieval side, slapping the same header onto every chunk helped vector search but hurt BM25 by making the company name too common, whereas generating tailored context for each chunk boosted both and brought recall up to 0.94. Better retrieval alone turned refusals into right answers without touching the generator, though adding an LLM step during ingestion can also subtly distort the original facts. As for citations, they only show where a claim came from, not whether the model read it right, while a missing citation is a cheap red flag that the model filled a gap from its own memory.

Finally, on the engineering side, running LLM evals costs way more than cached ingestion ($0.27–$0.55 vs. $0.12), so keeping free metrics around for quick checks is a must. Before guessing how a tweak will affect scores, it helps to ask which step of the pipeline it actually touches, citations change how answers are written, not what gets retrieved. On top of that, caching contexts keeps ingestion costs one-time, and putting full timestamps instead of just dates in filenames stops runs from overwriting each other.
