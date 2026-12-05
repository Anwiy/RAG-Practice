Decomposition Prediction:
1. cross_doc hit@5 after decomposition (now 1/3), and which of q43, q44 and q45 get fixed
= q44 and q45, because both has 2 subjects (company) that they are refering to. 
2. Simple hit@5 (now 22/23): up, same or down?
= down, because simple questions are clear enough that they don't need to be split. Keyword from the questions are enough for the RAG system to find the right answers.
3. Will q41 ("Did Elon Musk found Tesla?") be fixed? Hint: would an LLM split a question that names only one company?
= No, if q41 get split, there aren't enough context for the splitted question to be searched amongs the chunks, they will only find a chunk containing just "Elon Musk" and "Tesla" by itself, it'll hallucinate the LLM into giving an irrelevant answer.
4. Answer level: will q44 become correct? 
= Yes.


- **q43:** Which companies in these documents are headquartered in Texas?
- **q44:** Which was founded first, Microsoft or Nvidia?
- **q45:** Which was the bigger acquisition: Google buying Motorola Mobility, or Microsoft buying LinkedIn?

HyDE Prediction:
1. will hyde_vector beat 0.80, which of q39 and q40 gets found, and could HyDE hurt any category?
= Yes, Q39, Cross_doc


---

# Day 9 (Week 2, Day 2): Query rewriting, decomposition and HyDE

Settings for every run: clean setup, simple BM25 tokenizer, threshold 0.5, pool 5, generator gpt-4o (temperature 0).
Rewriter / HyDE model: gpt-4o-mini, temperature 0. Baselines: retrieval hybrid 0.83 / 0.72 (Day 5), answers 0.917 (Day 8).

## Goal
cross_doc retrieval ≥ 2/3 (from 1/3) and q44 correct in the answer eval, with no drop in simple (22/23).
**Result: partly met.** q44 became correct at the answer level; cross_doc did not improve overall (q44 gained, q45 lost).

## Part 1: Query decomposition (`--decompose`)

### Prompt iterations
| version | change | effect |
|---|---|---|
| v0 | first draft | doubled braces `{{ }}` (plain-text fill → invalid JSON examples), rule 6 mentioned `eval/eval_set.csv`, rules 2/3 conflicted for one-entity/many-facts questions. Fixed before running |
| v1 | option A: split only across entities | q44 split into nonsense: "Which was founded first, Microsoft?" + "... Nvidia?"; q43 never split (no entity named) |
| v2 | + rule 3b "comparisons → the underlying fact per entity" + Toyota/Honda example | q44 split correctly: "When was Microsoft founded?" + "When was Nvidia founded?". Stopped tuning here (overfitting risk with only 3 cross_doc questions) |

gpt-4o-mini still split 5 single-entity questions despite rule 2: q16, q34, q37, q39, q40.

### Retrieval results
| run | hit@5 | MRR | rank-1 |
|---|---|---|---|
| hybrid (sanity check, identical to Day 5) | 0.83 | 0.72 | 26 |
| decomposed, prompt v1 | 0.83 | 0.73 | 27 |
| decomposed, prompt v2 | 0.83 | 0.72 | 26 |

v2 changes vs hybrid: q34 2 → 1, q16 1 → 2 (unneeded sub-question "What is Windows Server 2003?"). q44 still scored a miss.

**Chat check of q44 (v2):** sub-questions correct; context held both company intro chunks ("Founded in 1975" / "Founded in 1993 by Jensen Huang"); answer "Microsoft 1975, Nvidia 1993, so Microsoft first" was correct. The retrieval eval under-scores q44 because its evidence phrase is pinned to line 144 (a caption-scrambled sentence), while the fact is also in the intro and infobox. Same quirk as q33.

### Answer results (`run_answer_eval.py --decompose`)
| run | correctness | C / P / I | faithful | OOS refused | false refusals |
|---|---|---|---|---|---|
| Day 8 baseline | 0.917 | 37 / 3 / 2 | 46/48 | 6/6 | q23, q44 |
| decomposition | 0.90 | 37 / 2 / 3 | 46/48 | 6/6 | q40, q45 |

| id | baseline → decomposition | what happened |
|---|---|---|
| q44 | incorrect (refusal) → **correct** | each company got its own search: **the real gain** |
| q45 | correct → **incorrect** (refusal) | LinkedIn chunk squeezed out: 2 sub-questions share 5 slots |
| q23 | honest refusal → **hallucination** | "$12.9B → $14.4B, +$1.5B" from GPT-4o's memory (docs say 12.7 → 14.1) |
| q40 | correct-but-unfaithful → partial, faithful | now admits the documents don't give the number of failures (more honest) |
| q42, q47 | grade changed, same answer | judge noise |
| q16 | faithful → unfaithful | unneeded sub-question pulled a useless chunk |

cross_doc answer score 0.67 before and after (q44 gained, q45 lost).

**Verdict: decomposition stays OFF by default** (kept as `--decompose`). One real gain, one real loss, one honest refusal turned into a hallucination, for an extra LLM call per question.

## Part 2: HyDE (`--hyde`)
Vector search with a gpt-4o-mini "fake encyclopedia passage"; BM25 keeps the original question; RRF top 5.

| run | hit@5 | MRR | rank-1 |
|---|---|---|---|
| vector (normal) | 0.80 | 0.64 | 21 |
| **hyde_vector** | 0.78 | **0.70** | **26** |
| hybrid (default) | 0.83 | 0.72 | 26 |
| hyde (fused) | 0.80 | 0.73 | 27 |

- Vector ranking improved most of any experiment: q12, q14, q18, q34, q37 moved to rank 1 (MRR +0.06, rank-1 21 → 26).
- Coverage did not improve: q07 dropped out of hyde_vector; fused hyde lost q45.
- After fusion the gain mostly disappears: BM25 already provided that help in hybrid.

What the fake passages showed:
| id | passage | lesson |
|---|---|---|
| q40 | correct ("Sept 28, 2008 … three unsuccessful attempts"), still not retrieved | messy questions are a **source-text problem**; no query trick fixes them |
| q23 | "$12.9 billion in 2013 to $14.4 billion in 2014" | the hallucinated numbers come from **model memory** |
| q43 | ExxonMobil, AT&T, Dell, Southwest Airlines | the model can't know which companies are in *these* documents |
| q39 | Musk "around $7 million" (wrong; $6.5M) | HyDE passages can't be trusted for facts |

Goal for HyDE (vector hit@5 > 0.80, a messy question found) **not met** → answer eval skipped.
**Verdict: HyDE stays OFF** (kept as `--hyde`).

## Prediction check
| prediction | result |
|---|---|
| Decomposition fixes q44 and q45 | **half right:** q44 fixed (answer level), q45 *lost* (shared slots); q43 untouched, as decomposition can't split it |
| Simple hit@5 goes down | **wrong:** stayed 22/23 (the rewriter split q34/q37 but they were still found) |
| q41 not fixed | **right:** never split, still partial-level at retrieval |
| q44 correct at answer level | **right** |
| HyDE vector beats 0.80 | **wrong:** 0.78 (but MRR 0.64 → 0.70) |
| HyDE finds q39 | **wrong:** neither q39 nor q40 found |
| HyDE hurts cross_doc | **right:** lost q45 in the fused list (cross_doc 1/3 → 0/3) |

## Day 9 conclusion
None of the three query techniques beat plain hybrid overall, but each answered a specific question:
1. Decomposition fixes comparison questions (q44) but shares the 5 context slots (q45).
2. HyDE improves vector ranking, not coverage; fused with BM25 it adds little.
3. Messy questions (q39, q40) can't be fixed at query time: they need cleaner source text.
4. Missing chunk + model memory = confident wrong numbers (q23 three times now) → Day 11 (firmer refusals).
5. The retrieval eval under-scores questions whose fact appears in several chunks (q33, q44) → let evidence accept alternatives (open item).

Defaults unchanged: hybrid, no rerank, no decomposition, no HyDE.

## Open follow-ups
- [ ] Optional experiment: give each sub-question its own slots (e.g. top 3 per sub-question) to test the q45 explanation
- [ ] Evidence alternatives ("any of these phrases") in the eval set
- [ ] Clean the source text (join lines broken by the PDF, strip infobox/caption text) for q39 / q40
- [ ] Day 11: firmer refusal so missing numbers aren't filled from memory (q23)

## What I learned
1. Decomposition to fix the multi-doc/cross-doc problem
2. rewriting prompts over and over again doesn't always fix the problem, it might be the data that is messed up
3. HyDE is a solution for spesific problem, like Decomposition, and if the two are implemented at the same time, it will just make things worse.
4. In this case, Decomposition and HyDE stays off because the default hybrid score is better.
