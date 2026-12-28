# PROJECT_CONTEXT.md: AI Engineering Sprint (RAG-BEGINNER)

> **Read this whole file before doing anything in this repo.** It is the single source of truth for the project's goals, schedule, current state, every decision made so far (with the reasons), the working rules between the learner and the AI mentor, and what comes next. It was written so that any AI assistant (Claude, Codex, Antigravity, or another) can continue the mentoring exactly where it stopped, in the same style.
>
> Last updated: **2026-12-14 22:30 (UTC+07:00)**, after Day 10. Current position: **Day 10 done, Day 11 next.**
>
> **Standing rule:** every suggestion, goal or schedule the mentor gives, and every decision the learner makes, is appended with a timestamp to the **Session log (§20) at the end of this file**.

---

## Table of contents
1. [What this project is](#1-what-this-project-is)
2. [The learner](#2-the-learner)
3. [How the mentor must work (rules and style)](#3-how-the-mentor-must-work-rules-and-style)
4. [Environment and setup](#4-environment-and-setup)
5. [Repository map](#5-repository-map)
6. [How the system works today](#6-how-the-system-works-today)
7. [The data (docs/)](#7-the-data-docs)
8. [The eval set](#8-the-eval-set)
9. [The evaluation tools](#9-the-evaluation-tools)
10. [Results history](#10-results-history)
11. [Decision log](#11-decision-log)
12. [Bugs, gotchas and lessons from mistakes](#12-bugs-gotchas-and-lessons-from-mistakes)
13. [Open problems and known weaknesses](#13-open-problems-and-known-weaknesses)
14. [The 56-day schedule (with status and adaptations)](#14-the-56-day-schedule-with-status-and-adaptations)
15. [Next session: Day 9 plan](#15-next-session-day-9-plan)
16. [Prompts in use (verbatim)](#16-prompts-in-use-verbatim)
17. [Commands cheat sheet](#17-commands-cheat-sheet)
18. [Glossary](#18-glossary)
19. [How to keep this file up to date](#19-how-to-keep-this-file-up-to-date)
20. [Session log (timestamped, append-only)](#20-session-log-timestamped-append-only)

---

## 1. What this project is

**Goal (product requirement):** become job-ready as an AI Engineer in about 2 months of self-study, studying **2 hours a day** (30 minutes learning, 90 minutes building), by following a 56-day schedule called the **AI Engineering Sprint**. The learner wants a portfolio that proves real engineering skill, not tutorial copying.

**Starting point:** the learner had built a basic RAG (retrieval-augmented generation) system by following a YouTube tutorial. That tutorial code is this repo. Week 1 turned it into a *measured* system with an eval set and a table of improvements.

**What success looks like (from the schedule):**
- Week 1: a RAG with an eval set and a table of numbers showing each improvement. **Done.**
- Week 2: answer quality (LLM judge, query rewriting, citations, honest "I don't know", UI).
- Weeks 3–5: tool calling, agents from scratch, LangGraph, MCP.
- Week 6: evals and observability (Langfuse, error analysis).
- Weeks 7–8: a capstone combining RAG, tools, an agent and evals, deployed with a public write-up.

**Capstone idea the learner has mentioned (from a separate conversation, not yet decided):** a self-categorizing personal RAG "second brain" / librarian connected to Google Drive or Google Calendar, something they would use daily; hosted on Vercel's free tier with a cloud vector DB such as Supabase, so it opens in a browser and they can keep adding to the "Library". Revisit this at Week 7, Day 1 (capstone spec).

**The schedule tracker:** a published claude.ai artifact named "AI Engineering Sprint" (`https://claude.ai/artifact/V167Mh9zyk3eqJyMYVmJ4g`). It shows all 56 days with checkboxes. Its start date was moved to **2026-10-16** (see Decision log). Days 1 and 2 are ticked there. On 2026-10-24 the learner said the artifact **does not need updating** any more; progress is tracked in this file and in git instead.

---

## 2. The learner

- Undergraduate student, self-studying alongside university and work. Early in their career and building a portfolio to land an AI Engineer job.
- Works on Windows (laptop), uses VS Code, PowerShell and Git Bash, GitHub repo `Anwiy/RAG-Practice`.
- Learns best by **doing, predicting, then checking**. Responds well to concrete examples from their own data.
- Sometimes misses days (life happens). The rule: **continue from the next unfinished day**, never skip ahead to the calendar date.
- Has said they are "a bit lazy" about bookkeeping: they are happy for the mentor to fill in results tables and notes, but they write the **"What I learned"** sections themselves, in their own words. When asked, the mentor provides fact-checked reference points for those sections so the learner "doesn't say random things".
- Found it hard to hand-label rows in a CSV ("hard to see"). Offer readable alternatives (a markdown table of only the interesting rows) instead of asking them to label in Excel.
- Wants **unambiguous** recommendations when they ask for one: "pick one and back it up with strong reasoning". They change their mind when shown a clear trade-off (e.g. reranking, see Decision log D-24).

---

## 3. How the mentor must work (rules and style)

### 3.1 Hard rules (stated by the learner, must always be followed)
1. **No code edits without approval.** Any change to the learner's code must be shown first and approved by them, so they know what will change or be deleted. (Stated 2026-10-26.)
2. **Every proposed code change must be presented in this format, before the code:**
   > **File:** `RAG.py`
   > **Location:** where in the file (function name, nearby line, approximate line number)
   > **Change:** what is added, replaced or deleted, with the code (a diff is good)
   > **What it affects:** what behaves differently afterwards, which scripts or commands are touched, and what stays the same
   (Stated 2026-10-26.) Number multiple changes ("Change 1", "Change 2") and ask "approve all, or which ones?". The learner may apply some changes themselves and ask the mentor to check and fix them.
3. Documentation/notes files (like `notes/*.md`) may be created or filled when the learner asks; they are not code. Never overwrite something the learner wrote: append, or fill only empty sections.
4. **Log everything, with a timestamp.** Every time the mentor makes a suggestion, sets a goal, or gives a schedule or plan to work towards, and every time the learner makes a decision (approves, rejects, chooses, changes a rule), append an entry to the **Session log (§20)** at the end of this file, in the same session, without being asked. (Stated 2026-12-04 22:53.) Rules for entries:
   - Timestamp format: `YYYY-MM-DD HH:MM (UTC+07:00)`, Asia/Jakarta time. Use the time of the learner's message (or the current time if no message time is available). Never guess a time; if unknown, write the date and `time unknown`.
   - Entry types: `SUGGESTION` (mentor proposes something), `GOAL` (a target to reach), `SCHEDULE` (a plan, day plan or ordering of work), `DECISION` (the learner decides; say what was decided and link the suggestion it answers).
   - One line per entry: `- **<timestamp>** · <TYPE> · <what> · <why / evidence, short>`. Reference decision numbers (D-xx) and files where useful.
   - **Append only.** Never edit or delete past entries; if something changes, add a new entry that says what it supersedes.
   - Important decisions also get a row in the Decision log (§11); the session log is the complete chronological record.

### 3.2 Teaching method (keep doing this)
- **Every day has two blocks:** *Learn (30 min)*: concepts, explained with examples from the learner's own documents and results; and *Build (90 min)*: code, runs, notes.
- **Predict before running.** Before every experiment the learner writes predictions in `notes/dayNN_*.md` (a number plus one line of reasoning). After the run, compare. If they have no idea how to guess, give one worked example and leading questions, not the answer.
- **Measure before fixing.** Never fix a quality problem before a baseline score exists. Real bugs (crashes, wrong output format) can be fixed immediately.
- **Change one thing per experiment**, so any score change has a single cause.
- **Noise rule:** with 41 scored retrieval questions, one question = 0.024. **Ignore differences under ~0.05** (about two questions). For answer evals, one question either way is noise (measured; see §10.3).
- **Look at the per-question results, not just the summary.** Which questions were gained, lost, moved; by category. Explain *why* with the actual chunks/answers.
- **Small TODOs for the learner.** Leave 2–8 line functions for them to write, with a docstring containing the spec, examples and a hint. Make the function `raise NotImplementedError("...")` until written so nothing fails silently. **Use raw docstrings (`r"""..."""`) whenever a hint contains backslashes** (a non-raw docstring once made the learner copy `\\s` instead of `\s`, see §12). If the learner asks the mentor to write a TODO, write it, test it, and explain it line by line.
- **Test before handing over.** Compile every edited file. For new scripts, do a dry run against fake modules in a temporary folder outside the project (no API spend), then check the real-data parts (e.g. that evidence phrases match the docs).
- **Verify facts against the documents** before writing any answer key or expected answer. Grep the actual `docs/*.txt`.
- **Be honest about the size of gains** (e.g. "+0.02 is inside the noise") and about the mentor's own mistakes (corrections were made openly several times: the GitHub rank example, the clean regex hint, the Tesla date in the answer key).
- **Push back when the learner's conclusion doesn't follow from the data** (e.g. Week 1 review #5: "apply cleaning/BM25/reranking immediately" was reframed as "build the eval set first, keep only what the numbers support").
- **Give unambiguous recommendations when asked**, with the reasoning tied to measured numbers.
- **End of each day:** fill/check notes, suggest the exact `git add` paths and a commit message, remind to tick the day. Preview the next day in one or two lines.
- **Explain errors as a teaching moment** (e.g. how to read a traceback: last line first, `^^^` markers, first frame in your own file).
- Keep replies focused; the learner reads on a laptop between other work.

### 3.3 Communication format the learner is used to
- Headings `## Day N: Topic`, then `### Learn (30 min)` and `### Build (90 min)`.
- Tables for results; bold for the key number; short bullet findings; a "prediction check"; "finish Day N" steps with commands in code blocks.

---

## 4. Environment and setup

| Item | Value |
|---|---|
| OS | Windows, laptop. Shells: PowerShell (`(venv) PS D:\...>`) and Git Bash (MINGW64) |
| Project path (current) | `D:\Self Project RAG\RAG-BEGINNER` |
| Project path (old, before a move in Oct 2026) | `D:\Self-Project\RAG-BEGINNER` |
| Python | 3.11.7, venv at `venv\` (created at the OLD path) |
| Git remote | `https://github.com/Anwiy/RAG-Practice.git`, branch `main` |
| Secrets | `.env` holds `OPENAI_API_KEY` and `HF_TOKEN` (Hugging Face read token). Never print, paste or commit them. `.gitignore` excludes `.env`. |
| Key packages (requirements.txt) | langchain 0.3.27, langchain-openai 0.3.32, langchain-community 0.3.29, langchain-chroma 0.2.5, langchain-text-splitters 0.3.9, chromadb 1.0.20, rank-bm25 0.2.2, openai 1.101.0, python-dotenv 1.1.1, torch 2.8.0. `sentence-transformers` was installed on Day 6 but is **not yet in requirements.txt** (add it, e.g. from `python -m pip freeze`, after approval). |
| Models | Embeddings `text-embedding-3-small` (OpenAI). Generator `gpt-4o`, temperature 0. Judges `gpt-4o`, temperature 0, JSON mode. Reranker (optional, off) `cross-encoder/ms-marco-MiniLM-L-6-v2` from Hugging Face. |

**Important environment gotchas**
- **Use `python -m pip ...`, never `pip ...`.** Because the project folder was moved, every `.exe` launcher in `venv\Scripts\` (pip.exe, hf.exe, ...) still points to the old path and fails with "Fatal error in launcher". `python.exe` and the activate script still work. (Rebuilding the venv would also fix it; not done.)
- Before installing, check the right Python: `python -c "import sys; print(sys.prefix)"` must print `D:\Self Project RAG\RAG-BEGINNER\venv`.
- Run every script **from the project folder** (paths like `docs/`, `db/`, `eval/` are relative).
- The Hugging Face warning "You are sending unauthenticated requests to the HF Hub" was about the reranker download; fixed by adding `HF_TOKEN=...` to `.env` (no quotes, no spaces). Optional alternative: `$env:HF_HUB_OFFLINE="1"`.
- If a CSV is open in Excel, Windows locks it (writes fail with "Permission denied").
- `.gitignore` excludes: `.env`, `db/`, `__pycache__/`, `*.pyc`, `*.pyo`, `venv/`, `.venv/`, `logs/`, `.logs/`, `.vscode/`, `.idea/`, swap files, `.DS_Store`, `Thumbs.db`.
- Git habits: use `git add <paths>` for new files (`git commit -a` only stages already-tracked files). Run `git pull` before working if anything was edited on GitHub (a README created on github.com once caused a rejected push; fixed with `git pull --rebase`). **Never `git push --force`.**

---

## 5. Repository map

```
RAG-BEGINNER/
├── AGENTS.md                 # short pointer + hard rules for AI agents (read this file next)
├── PROJECT_CONTEXT.md        # THIS FILE
├── README.md                 # one line so far ("This is my process of learning to become an AI Engineer, starting with RAG"); Week 2 Day 7 rewrites it with numbers
├── RAG.py                    # the RAG: retrievers, RRF, optional reranker, generate_answer(), interactive chat
├── chunking.py               # SINGLE place that decides chunking; SETUPS dict; clean_text(); load_chunks(); db_dir()
├── ingestion_pipeline.py     # builds a Chroma vector DB for one chunking setup
├── requirements.txt
├── docs/                     # the 5 source documents (Google, Microsoft, Nvidia, SpaceX, Tesla .txt). Only *.txt is loaded.
├── db/                       # Chroma DBs, one folder per setup (gitignored)
│   ├── chroma_db/            #   "baseline" setup
│   ├── chroma_recursive/
│   ├── chroma_recursive_400/ #   (renamed from chroma_clean_400, see D-14)
│   ├── chroma_recursive_1200/#   (renamed from chroma_clean_1200)
│   └── chroma_clean/         #   CURRENT DEFAULT (rebuilt after the regex fix)
├── eval/
│   ├── eval_set.csv          # 48 questions with expected answers and evidence phrases
│   ├── run_eval.py           # RETRIEVAL eval: hit@5 and MRR, no LLM calls
│   ├── run_answer_eval.py    # ANSWER eval: generate answers + 2 GPT-4o judges
│   ├── results/              # one CSV per run, named after the exact settings
│   └── RAG_Eval_Test_Set-v3.csv  # obsolete draft of the eval set (safe to delete; kept so far)
├── notes/
│   ├── day01_questions.md    # the 20 Day 1 test questions + 2 follow-up chains, with verified answers and source lines
│   ├── day01_failures.md     # learner's Day 1 failure log
│   ├── day03_baseline.md     # 3 concept answers, hand-scored ranks, predictions vs baseline
│   ├── day04_chunking.md     # chunking experiments, results, findings, the 8 always-missed questions
│   ├── day05_hybrid.md       # BM25 tokenizer / threshold / pool experiments
│   ├── day06_rerank.md       # reranking, ceiling analysis, timings, decision
│   ├── week1_review.md       # Week 1 results table + learner's "What I learned"
│   └── day08_judge.md        # LLM-as-judge: predictions, results, judge check, noise, rerank re-test, learnings
├── reference/                # old tutorial scripts kept for copying from (not run)
│   ├── 2_retrieval_pipeline.py      # single fixed question, top-5 vector, GPT-4o
│   └── history_aware_generation.py  # chat with memory: rewrites follow-up questions to standalone (port this in Week 2)
└── logs/runs.jsonl           # one JSON line per CHAT question (not eval): query, vector/bm25 results with source, hybrid, answer (gitignored)
```

**Name history:** `1_ingestion_pipeline.py` → `ingestion_pipeline.py`; `3_hybrid_search.py` → `RAG.py`; `2_retrieval_pipeline.py` and `history_aware_generation.py` → `reference/`.

**Git history (all commits):**
| commit | message |
|---|---|
| fdd407b | First Commit |
| 4607ba4 | RAG Day 1 |
| 4b8d0c4 | Day 1: practicing hybrid RAG baseline, run logging, running test questions, and logging failures |
| 81a51e9 | Create README.md (made on github.com) |
| 7cf5a28 | Day 2: 48 questions for the eval set with evidence phrases |
| 6d73277 | Day 3: baseline by hand + run_eval.py baseline |
| 7350b18 | Day 4: chunking experiments; clean + recursive 800/150 wins |
| ac524ec | Day 5: BM25 tokenizer fix, hybrid 0.83 / 0.72 |
| 0fd3168 | Day 6: cross-encoder reranking, 0.85 / 0.74, ceiling analysis |
| fcd55c1 | Day 7: Week 1 review; reranking stays off (+1 question for +2.1 s) |
| d1372f3 | Day 8: LLM-as-judge, correctness 0.92 / faithfulness 0.96, rerank stays off |

---

## 6. How the system works today

### 6.1 Pipeline
```
docs/*.txt
  │  chunking.load_chunks("clean_context"): remove Notes/References section, RecursiveCharacterTextSplitter(800, overlap 150),
  │  then gpt-4o-mini writes 1–2 situating sentences per chunk (cached in db/contexts_clean_context.json) and prepends them
  ▼
658 chunks ──► ingestion_pipeline.py clean_context ──► Chroma (db/chroma_clean_context), cosine, text-embedding-3-small
  │
  ├─► BM25Retriever (in memory, built at RAG.py import, tokenizer = bm25_tokenize: lowercase + \w+ runs)
  │
question
  ├─► vector search: top POOL chunks with relevance score >= 0.5 (may return 0 chunks)
  ├─► BM25: top POOL chunks
  ▼
Reciprocal Rank Fusion (score 1/(rank+60) summed across lists, rank counted from 0) → top 5 (original Documents, metadata kept)
  │   (optional, OFF: fuse 2×POOL candidates, cross-encoder rerank → top 5)
  ▼
generate_answer(question, top5) → GPT-4o (temperature 0), chunks numbered "[n] (File.txt)", "use only these documents /
  │  say you don't have enough information" + learner's CITATION_RULES (cite [n] after each claim)
  ▼
answer with [n] citations (chat prints it, a Sources list of the cited chunks and the cost; logs to logs/runs.jsonl)
```

### 6.2 Current defaults (Day 5 winner + Day 8 settings + Day 10 contexts and citations)
| Setting | Value | Where set | Why |
|---|---|---|---|
| Chunking setup | **`clean_context`** (= `clean`: recursive 800/150, references removed, **+ gpt-4o-mini context per chunk**) | `chunking.ACTIVE_SETUP` (env `RAG_SETUP`); also the default `setup` of both eval scripts | Day 10 winner (D-39); `clean` was the Day 4 winner (D-13) |
| BM25 tokenizer | `simple` (lowercase, strip punctuation) | `RAG.BM25_TOKENIZER` (env `RAG_BM25_TOKENIZER`) | Day 5: BM25 0.59 → 0.76 (D-16) |
| Vector threshold | 0.5 relevance | `RAG.THRESHOLD` (env `RAG_THRESHOLD`; `"none"` disables) | Kept for refusals (D-17) |
| Pool | 5 per retriever | `RAG.POOL` (env `RAG_POOL`) | Bigger pool gave nothing without reranking (D-18) |
| Rerank | **off** | `RAG.RERANK` (env `RAG_RERANK`) | +1 question for +2.1 s/question; caused a hallucination on q23 (D-24, D-31) |
| Decomposition | **off** | `RAG.DECOMPOSE` (env `RAG_DECOMPOSE`), flag `--decompose` | fixed q44, lost q45, q23 hallucinated (D-34) |
| HyDE | **off** | `RAG.HYDE` (env `RAG_HYDE`), flag `--hyde` | better vector ranking, no coverage gain (D-35) |
| Rewriter / HyDE model | gpt-4o-mini, temperature 0 | `RAG.REWRITE_MODEL` | cheap, used only when decomposition or HyDE is on |
| Generator | gpt-4o, temperature 0 | `RAG.model` | Less run-to-run noise (D-30) |
| Citations | **on**: numbered `[n] (File.txt)` chunks + `CITATION_RULES` | `RAG.generate_answer` | Day 10 (D-40) |
| Context writer | gpt-4o-mini, window 3,000 chars around the chunk | `chunking.CONTEXT_MODEL`, `CONTEXT_WINDOW` | only runs at ingestion; cached |

**Headline numbers with these defaults (Day 10):** retrieval hybrid hit@5 **0.88**, MRR **0.72**, context recall **0.94** (full 0.90); answer correctness **0.94** (judge v2; ≈0.93 without q44's memory answer), faithfulness **0.96**, out-of-scope refused **6/6**, every in-scope answer cited.

### 6.3 Code details worth knowing
- **`RAG.py`** builds everything **at import time** (DB connection, chunk loading, BM25, optional reranker). That is why the eval scripts set environment variables *before* `from RAG import ...`.
- `RAG.py` exits with a helpful message if the setup's DB folder doesn't exist (`Run: python ingestion_pipeline.py <setup>`).
- `bm25_tokenize(text)`: `re.findall(r"\w+", text.lower())`, written by the learner on Day 5. Used for both chunks and queries via `preprocess_func`.
- `reciprocal_rank_fusion(vector_docs, bm25_docs, k=5)`: dedups by `page_content`. Until Day 10 it returned new `Document(page_content=...)` objects and dropped metadata; **since Day 10 it returns the first original Document seen for each text, so `metadata["source"]` survives**. Its `k` parameter means "how many to return"; the RRF constant 60 is hard-coded. Ranks start at 0 so it uses `1/(rank+60)` instead of the textbook `1/(rank+1+60)` (ordering is identical).
- `rerank(question, docs, top_n=5)`: written by the learner on Day 6: `reranker.predict([(question, d.page_content) ...])`, sort descending, return top_n. The `CrossEncoder` is only loaded when `RERANK == "on"`.
- `generate_answer(question, docs)`: added Day 8 so the chat and the answer eval use the **exact same prompt**.
- Day 9: `reciprocal_rank_fusion(*ranked_lists, k=5)` now fuses any number of lists (identical results for two lists, verified). `decompose()` / `retrieve_decomposed()` use the learner's `DECOMPOSE_PROMPT` (v2: split only across entities; comparisons become one fact query per entity) via gpt-4o-mini in JSON mode, max 3 sub-questions, fallback to the original question. `hyde()` / `retrieve_hyde()` use the learner's `HYDE_PROMPT` (2–4 sentence encyclopedia-style passage); HyDE replaces only the vector query, BM25 keeps the original question. Both eval scripts accept `--decompose` / `--hyde` (only one of rerank/decompose/hyde at a time) and save `sub_questions` / `hyde_passage` columns.
- **Day 10:** `source_name(doc)` (`docs\Google.txt` → `Google.txt`), `cited_numbers(text)` (reads `[1][3]` and `[2, 4]`), `CITATION_RULES` (learner). `generate_answer` stops with a message if `CITATION_RULES` is `TODO`. `ask_question()` prints `[n] File.txt:` previews, the answer, a Sources list of cited chunks (flags invalid numbers) and `[cost] this question / session total`. `log_run()` stores `hybrid` as `{source, text}`.
- **`costs.py` (Day 10):** `COSTS` tracker. LangChain callback handlers (`COSTS.handler(label)`) on every ChatOpenAI (generator, rewriter, hyde, judges, recall judge, context writer) read token usage; `add_embedding()` counts ingestion embeddings with tiktoken (query embeddings not counted). `COSTS.report(title)` prints a table by label/model; `COSTS.save(title)` appends to `logs/costs.jsonl`. `PRICES` per 1M tokens came from third-party pages: **verify on OpenAI's pricing page**.
- `ask_question()` (chat) always uses plain hybrid top 5. **It does not call `rerank()` even if `RERANK=on`**; only the evals use reranking. Fine while reranking is off.
- `chat_history = []` exists but is unused (no conversation memory yet).
- Unused imports remain in `RAG.py` (`DirectoryLoader`, `TextLoader`, `CharacterTextSplitter`). Harmless.
- **`chunking.py`**: `SETUPS` = `baseline` (character 800/0, no clean), `recursive` (800/150), `clean` (800/150 + clean), `clean_header` (+ `Document: <name> (Wikipedia article)` header, Day 10, off), `clean_context` (+ generated context, Day 10, **default**), `recursive_400` (400/80), `recursive_1200` (1200/200), and `clean_400`/`clean_1200` which are **defined but have never been built or run**. `db_dir("baseline")` = `db/chroma_db`, others `db/chroma_<setup>`. `clean_text()` cuts at the first line that is exactly `Notes` or `References` (learner wrote it on Day 4; the regex bug story is in §12). Day 10: `chunk_header()` (learner), `CONTEXT_PROMPT` (learner, §16.4), `contextualize(chunks, documents, setup)`: window of `CONTEXT_WINDOW` chars centred on the chunk (needs `add_start_index`), cache `db/contexts_<setup>.json` keyed `source|start_index`, saved every 25, prints `[contexts] N newly written, M read from …`. **The cache is in `db/`, which the mentor must not read without the learner's explicit permission.**
- **`ingestion_pipeline.py <setup>`**: defaults to **`baseline`** when no argument is given (inconsistent with `ACTIVE_SETUP` defaulting to `clean`, so always pass the setup name). It **skips building if the DB folder already exists**: to rebuild a setup you must delete its `db/chroma_<setup>` folder first.

---

## 7. The data (docs/)

Five English Wikipedia articles converted from PDF to text: **Google, Microsoft, Nvidia, SpaceX, Tesla**. About 1.09 M characters in total.

**Data problems found (Day 1 and Day 4), which drive most remaining failures:**
1. **About two-thirds of each file is the Notes/References section** (citation lines like `73. Arrington, Michael (October 9, 2006). "Google Has Acquired YouTube" (https://...)`). On Day 1, 34 of 130 context slots (26%) were filled with citations.
2. **Blank lines (`\n\n`) inside sentences** from the PDF conversion. The splitter cut sentences there. Example (q39): "the company raised US$7.5 million (equivalent to `[blank line]` $12.5 million in 2024) in series A funding, including $6.5 million…", so a chunk starts with "$12.5 million in 2024) in series A funding" and the model answers "$12.5 million". Still failing today.
3. **Infobox/sidebar and image-caption text woven into sentences** (e.g. SpaceX intro mixed with "Company type Private", "Industry Space"; Project Mu sentence mixed with "Apollo 11 astronaut Buzz Aldrin").
4. Hidden **non-breaking spaces (`\xa0`)** inside numbers like `$12.5\xa0 million`.
5. **Tables** lose their headers: Google's financial table rows ("2013 55.5 12.7 47,756") are ~20 lines below the "Revenue / Net income / Employees" and "in billion USD" headers.

**Effect of cleaning (removing Notes/References):**
| file | raw chars | cleaned chars |
|---|---|---|
| Google | 232,201 | 75,426 |
| Microsoft | 201,014 | 79,002 |
| Nvidia | 148,417 | 52,014 |
| SpaceX | 206,132 | 64,867 |
| Tesla | 299,196 | 99,563 |
| **total** | **1,086,960** | **~370,900** |

Cleaning removed **none of the 52 evidence phrases** (checked). The `clean` vector DB is 9 MB vs 35 MB for `recursive`. The `clean` setup produces **658 chunks**.

**Useful facts discovered in the docs** (for writing questions): Netflix appears nowhere; Apple is mentioned ~90 times but never its founding date; `BackRub` appears exactly once in the cleaned text and `was` 451 times; `Nvidia` 182 times as a token but `Nvidia?` 0 times (that was the BM25 tokenizer bug). Tesla incorporation date is "July 1, 2003" (line 60 of Tesla.txt) as well as "July 2003" (line 8).

---

## 8. The eval set

File: `eval/eval_set.csv`, **48 rows**. Columns: `id, question, expected_answer, source_file, evidence, category`.

### 8.1 Rules (decided Day 2)
- `evidence` = a short **exact phrase copied from the raw .txt**, ideally 20–60 characters, distinctive. A chunk "contains the answer" if it contains the phrase **after whitespace normalization** (lowercase, `\xa0` → space, collapse all whitespace). Phrases, never chunk numbers (they survive re-chunking).
- Questions needing two passages: two phrases separated by ` | `. **All** phrases must be present; the rank is where the last one appears.
- `source_file`: one file name, or `A.txt|B.txt` for cross-document questions.
- Out-of-scope rows: empty `source_file` and `evidence`; `expected_answer` = `REFUSE`. They are skipped by the retrieval eval and scored on refusal by the answer eval.
- The vague row (q47) has empty evidence; expected answer: "Ask which company, or list the CEO of each company".
- Questions should be phrased the way a real user would ask, not copied from the document's wording (several were rewritten on Day 2: q07, q12, q14, q19, q22).

### 8.2 Composition
| category | n | ids | meaning |
|---|---|---|---|
| simple | 23 | q03–q15, q17, q19, q21, q22, q24, q31–q34, q37 | one fact, one place |
| hard | 5 | q16, q18, q20, q23, q25 | indirect wording or a table (q23) |
| out_of_scope | 6 | q26–q30, q46 | must refuse (Netflix, iPhone 17, Tesla stock price on a date, Vision Pro price, Netflix CEO, Apple founding date) |
| messy | 3 | q38, q39, q40 | answer sits in PDF-scrambled text |
| cross_doc | 3 | q43, q44, q45 | needs two different documents |
| keyword | 2 | q35, q36 | rare exact words (BM25 test) |
| multi_passage | 2 | q41, q42 | two passages in one document |
| number | 1 | q01 | numeric answer |
| table | 1 | q02 | answer in a table |
| vague | 1 | q47 | "Who is the CEO?" |
| paraphrase | 1 | q48 | no keyword overlap (PageRank question) |

**By document:** Microsoft 20, Google 14, Nvidia 4, Tesla 4, SpaceX 2 (counting cross-doc rows for both). **Known imbalance:** SpaceX is under-represented; adding 2–3 SpaceX questions was suggested and is still open.

- q01–q25: written by the learner on Day 2 (mostly deep in article bodies).
- q26–q30: learner's out-of-scope questions.
- q31–q48: the Day 1 test questions converted (q31 GitHub $7.5B, q32 Google founding, q33 Denny's, q34 Tesla incorporation, q35 Nvidia founders, q36 BackRub, q37 Bechtolsheim $100,000, q38 Pichai CEO date, q39 Tesla Series A, q40 SpaceX first orbit, q41 Did Musk found Tesla, q42 Nvidia–Arm deal, q43 Texas HQs, q44 Microsoft vs Nvidia founded first, q45 LinkedIn vs Motorola Mobility, q46 Apple founded, q47 Who is the CEO, q48 PageRank).
- Two duplicate out-of-scope rows were removed on Day 2 ("Who founded Netflix?", "Tesla's stock price today").
- Day 1 also has **two follow-up chains** (not in the CSV; kept in `notes/day01_questions.md` for Week 2 memory work): Chain A "When did Google acquire YouTube?" → "How much did they pay?" → "Was it paid in cash?" (Oct 9, 2006; $1.65B; in Google stock). Chain B "Where is SpaceX headquartered?" → "Where was it before that?" → "Why did it move?" (Starbase, Texas; Hawthorne, California; Musk cited California bill AB1955, posted on X July 16, 2024).

---

## 9. The evaluation tools

### 9.1 Retrieval eval: `eval/run_eval.py`
- Scores the **41 rows with evidence**. **No LLM calls** (only query embeddings), so it is nearly free, deterministic and fast (~1 min).
- For each question it retrieves and records the rank (1–5, or blank) of the first position where **all** evidence phrases have appeared, for `vector`, `bm25`, `hybrid`, and with `--rerank` also `candidates` (the full fused list up to 2×POOL, the *ceiling*) and `reranked`.
- Metrics: **hit@5** (fraction found in top 5) and **MRR** (mean of 1/rank, 0 for a miss). Also prints hit@5 by category, the ceiling, and average rerank seconds per question.
- Functions written for/with the learner: `normalize()` (lowercase, `\xa0`→space, collapse whitespace, strip) and `hit_rank()` (checklist over chunks; returns the rank when all phrases have been seen, else None). The mentor wrote both at the learner's request and verified them against the learner's hand-scored answer key (GitHub 5, Google founded 1, Series A miss, Texas miss, PageRank 2).
- Options: `setup` (positional, default **`clean_context`** since Day 10), `--tokenizer default|simple` (default simple), `--threshold 0.5|none`, `--pool N` (default 5), `--rerank`, `--decompose`, `--hyde` (one of these three at a time), **`--recall`** (Day 10).
- **`--recall` (Day 10, costs ~$0.27 per run):** LLM context recall, RAGAS-style and question-focused. gpt-4o (JSON) splits the expected answer into claims and checks each against the top 5 chunks (learner's `CONTEXT_RECALL_PROMPT`, §16.6); score = supported / total, computed in code. Columns `recall_list, recall, recall_claims, recall_missing, recall_reason`; summary: mean, full-recall share, by category, and two DISAGREE lists (phrase found but recall < 1; phrase missing but recall = 1). **Main retrieval-quality metric since Day 10 (D-36)**; hit@5/MRR remain the free quick check.
- Output: `eval/results/<date>[_HHMM]_<setup>_tok-<t>_thr-<x>_pool-<n>[_rerank|_decomp|_hyde][_recall].csv` (time added 2026-12-14 22:18, D-42) with columns `id, category, vector_rank, bm25_rank, hybrid_rank[, candidates_rank, reranked_rank]`. (Files from before Day 5 have shorter names like `2026-10-24_clean.csv`.)

### 9.2 Answer eval: `eval/run_answer_eval.py` (Week 2, Day 1)
- Runs **all 48 questions**: retrieves the same top 5 as the chat, calls `generate_answer()`, then two judges (GPT-4o, temperature 0, `response_format={"type":"json_object"}`):
  - **Correctness judge** (`CORRECTNESS_PROMPT`, v2): CORRECT / PARTIAL / INCORRECT vs `expected_answer`; `REFUSE` rows are correct only if the system refuses.
  - **Faithfulness judge** (`FAITHFULNESS_PROMPT`, written by the learner): decomposes the answer into atomic claims with evidence quotes; FAITHFUL only if every claim is supported by the chunks; **a refusal is FAITHFUL only if the chunks really lack the answer** (stricter than the original TODO, chosen deliberately). It receives the question, chunks and answer.
- Prompts are filled by a plain-text `fill()` (so single `{}` braces in JSON examples are fine). The word "JSON" must appear in each prompt or the API refuses JSON mode.
- Prints: in-scope correctness score (CORRECT=1, PARTIAL=0.5, INCORRECT=0), counts, "refused although answerable" list, faithfulness rate, out-of-scope refused, judge errors, the 2×2 diagnosis table (correct/partial/incorrect × faithful/unfaithful) and score by category.
- Output: `eval/results/answers_<date>_<settings>.csv` with `id, category, question, expected_answer, answer, correctness, correctness_reason, faithfulness, faithfulness_reason, human_label`. Until 2026-12-14 the same date + settings overwrote the earlier file; **since D-42 the file name includes the time** (`answers_<date>_<HHMM>_<settings>.csv`). Day 10 columns: `sub_questions`, `hyde_passage`, **`citations`, `bad_citations`**; summary adds **answered without any citation** and **invalid citation numbers** (free checks). Ends with a cost report (~$0.55 per run).
- Cost: about 48 generations + 96 judge calls per run with GPT-4o (roughly a dollar or less; check current OpenAI pricing). Takes ~5–10 minutes.

### 9.3 How to read the 2×2 (taught Day 8)
| | Faithful to chunks | Not faithful |
|---|---|---|
| **Correct** | system works | lucky: model used its own knowledge |
| **Incorrect** | retrieval/data problem: model faithfully repeated a bad/incomplete chunk, or honestly refused | hallucination (or, under the learner's refusal rule, a false refusal) |

---

## 10. Results history

### 10.1 Retrieval (41 scored questions, k = 5)
| date | run | vector hit/MRR | bm25 hit/MRR | hybrid hit@5 | hybrid MRR | rank-1 hits | notes |
|---|---|---|---|---|---|---|---|
| 10-20 | **baseline** (character 800/0, raw docs, default tokenizer) | 0.78 / 0.57 | 0.56 / 0.46 | **0.78** | **0.60** | 21 | Day 3 baseline. Learner predicted ~0.25–0.30 |
| 10-24 | recursive 800/150 | 0.80 | 0.56 | 0.80 | 0.64 | 23 | gained q42 |
| 10-24 | recursive 400/80 (no clean) | 0.78 | 0.59 | 0.73 | 0.68 | 27 | best ranking, lost q35, q48 |
| 10-24 | recursive 1200/200 (no clean) | 0.73 | 0.61 | 0.80 | 0.61 | 19 | found table q23; more vector misses (threshold) |
| 10-24 | **clean** (recursive 800/150 + references removed) | 0.80 / 0.64 | 0.59 / 0.47 | **0.80** | **0.66** | 24 | **Day 4 winner**; vector ranked right chunk higher on 8 questions, lower on none |
| 10-26 | clean, tokenizer default, thr 0.5, pool 5 | 0.80 / 0.64 | 0.59 / 0.47 | 0.80 | 0.66 | | sanity check, reproduces Day 4 |
| 10-26 | **clean, tokenizer simple**, thr 0.5, pool 5 | 0.80 / 0.64 | **0.76 / 0.63** | **0.83** | **0.72** | 26 | **Day 5 winner** = current default; first cross_doc hit (q45) |
| 10-26 | + threshold none | 0.80 / 0.64 | 0.76 / 0.63 | 0.80 | 0.71 | | lost q45 (weak vector chunks took the slots) |
| 10-26 | + threshold none, pool 10 | 0.80 / 0.64 | 0.76 / 0.63 | 0.80 | 0.70 | | nothing gained |
| 11-08 | pool 10 + rerank | | | hybrid 0.83 / 0.70 | **reranked 0.83 / 0.74** | 27 | ceiling 0.83 = nothing to rescue; 1.29 s/question |
| 11-08 | pool 20 + rerank | | | hybrid 0.83 / 0.70 | **reranked 0.85 / 0.74** | 27 | ceiling 0.90; rescued q40 (from candidate 7); q41, q44 in pool (23, 26) but dropped; 2.10 s/question |

**Hit@5 by category over Week 1:**
| category | n | Day 3 | Day 4 | Day 5 | Day 6 (rerank p20) |
|---|---|---|---|---|---|
| simple | 23 | 22 | 22 | 22 | 22 |
| hard | 5 | 4 | 4 | 4 | 4 |
| keyword | 2 | 2 | 2 | 2 | 2 |
| messy | 3 | 1 | 1 | 1 | 2 |
| multi_passage | 2 | 0 | 1 | 1 | 1 |
| cross_doc | 3 | 0 | 0 | 1 | 1 |
| number/table/paraphrase | 3 | 3 | 3 | 3 | 3 |

**Questions still missed by retrieval with the current default:** q23 (table), q33 (Denny's, eval quirk), q39 (messy Series A), q40 (messy first orbit), q41 (multi_passage), q43, q44 (cross_doc). With rerank pool 20: q40 found; others still missed. **Never in the top 40 at all:** q23, q33, q39, q43.

**Split by question origin (Day 3):** learner's q01–q25: hybrid 0.96; Day 1 q31–q48: 0.50. The overall number averages a very good group and a bad one.

### 10.2 Day 1 manual test (before any eval tooling, 2026-10-07)
20 questions + 2 chains on the original tutorial RAG: 13 pass, 2 partial (Did Musk found Tesla missed the 2009 settlement; "Who is the CEO?" refused instead of asking), 5 fail (Tesla Series A "$12.5M", SpaceX first orbit, Texas HQs, Microsoft vs Nvidia, LinkedIn vs Motorola). Both chains broke on follow-ups (no memory). Every failure was retrieval or data, none was the model.

### 10.3 Answer eval (48 questions; 42 in-scope + 6 out-of-scope)
| date | judge | generator temp | rerank | correctness | C / P / I | faithful | OOS refused | false refusals | notes |
|---|---|---|---|---|---|---|---|---|---|
| 11-23 | v1 | default | off | 0.917 | 36 / 5 / 1 | 47/48 | 6/6 | q23, q44 | v1 judge mis-graded refusals as correct |
| 12-02 | v1 | default | off | 0.929 | 37 / 4 / 1 | 47/48 | 6/6 | q23, q44 | same; noise vs 11-23 = 1 question |
| 12-03 | **v2** | default | off | 0.893 | 36 / 3 / 3 | 46/48 | 6/6 | q23, q36, q44 | q36 BackRub randomly refused; file later overwritten |
| 12-03 | **v2** | **0** | off | **0.917** | 37 / 3 / 2 | **46/48** | **6/6** | q23, q44 | **current baseline** (`answers_2026-12-03_..._pool-5.csv`) |
| 12-03 | v2 | 0 | pool 20 | 0.929 | 38 / 2 / 2 | 46/48 | 6/6 | q44 | q40 fixed, q23 became a hallucination, q42 judge noise |

**Judge quality:** v1 agreed with the mentor's review on only ~6/10 of the reviewed rows (graded q23/q44 refusals CORRECT, used outside knowledge on q12, penalized q31 for unasked dates). v2 agreed on **46/48**; it is slightly lenient: q41 should be PARTIAL (misses the 2009 co-founder settlement), q47 should be INCORRECT. Mentor-adjusted true score ≈ **0.87–0.90**. This review was a second AI's opinion, not a human's; the learner opted out of hand labeling.

**Noise:** identical settings differ by about one question between runs; even at temperature 0 only 29/48 answers were word-for-word identical between the rerank and no-rerank runs.

**Imperfect answers in the current baseline (12-03, v2, temp 0, no rerank):**
| id | verdict | cause |
|---|---|---|
| q23 | incorrect, faithful | table chunk not retrieved → honest refusal |
| q44 | incorrect, faithful | Microsoft founding chunk not retrieved (cross-doc) → honest refusal |
| q39 | partial, faithful | repeats the broken chunk: "$12.5 million" |
| q42 | partial, faithful | omits $40B and announcement date (judge inconsistent) |
| q47 | partial, faithful | "Who is the CEO?" → "Elon Musk" instead of asking which company |
| q40 | correct, unfaithful | "three failed attempts" chunk missing; GPT-4o filled from memory (correct by luck) |
| q36 | correct, unfaithful | added "PageRank was influenced by BackRub", not in chunks |

### 10.4 Day 9: query techniques (2026-12-05)
| run | retrieval hit@5 / MRR | answer correctness | notes |
|---|---|---|---|
| hybrid (default) | 0.83 / 0.72 | 0.917 (Day 8) | baseline |
| `--decompose` (prompt v2) | 0.83 / 0.72 | 0.90 (37/2/3) | q44 fixed (answer level), q45 lost (shared slots), q23 hallucinated, q40 more honest |
| `--hyde` vector only | 0.78 / 0.70 (vector was 0.80 / 0.64) | not run | rank-1 21 → 26, no coverage gain |
| `--hyde` fused | 0.80 / 0.73 | not run | lost q45 |
Details: `notes/day09_rewrite.md`.

**Main conclusion so far:** when the right chunk is retrieved, the RAG answers correctly and faithfully. Hallucinations appear only when the needed chunk is **missing** and GPT-4o fills the gap from memory (q40 without rerank; q23 with rerank: "$12.9B → $14.4B, +$1.5B" from GPT-4o's memory, while the docs say 12.7 → 14.1). The fix is better retrieval and firmer refusal, not a bigger model.

### 10.5 Day 10: context recall, Contextual Retrieval, citations (2026-12-14)
| run | vector | BM25 | hybrid hit@5 / MRR | context recall (full) | notes |
|---|---|---|---|---|---|
| clean | 0.80 / 0.64 | 0.76 / 0.63 | 0.83 / 0.72 | 0.89 (0.85) | recall judge right on all 3 disagreements (q33, q36, q43) |
| clean_header | 0.85 / 0.68 | 0.73 / 0.64 | 0.80 / 0.72 | 0.91 (0.85) | +q23, q40; −q32, q45; constant header dilutes BM25 |
| **clean_context** | 0.83 / 0.68 | **0.83 / 0.68** | **0.88 / 0.72** | **0.94 (0.90)** | **best of the project**; +q23, q33, q36, q39 (partly); no recall losses |

| answer run | correctness | C / P / I | faithful | false refusals | notes |
|---|---|---|---|---|---|
| clean_context | 0.93 | 38 / 2 / 2 | 47/48 | q44 | q23, q42 fixed; q36 faithful; **q38 broke** ("August 10, 2015", from a condensed context) |
| **clean_context + citations** | **0.94** | 38 / 3 / 1 | 46/48 | none | 0 uncited, 0 invalid; **q44 CORRECT but UNFAITHFUL (memory: "it is known that Microsoft was founded in 1975")**; q42 judge noise |

Costs tracked from 2026-12-14 (`logs/costs.jsonl`): ingestion contexts $0.124 (658 gpt-4o-mini calls) · `--recall` run $0.274 · answer eval $0.525 / $0.547. Measuring costs ~4× the improvement.
Details: `notes/day10_metadata.md`.

---

## 11. Decision log
Each entry: date, decision, reason, evidence. Newest last.

| # | date | decision | reason / evidence |
|---|---|---|---|
| D-1 | 2026-10-07 | Follow the 56-day "AI Engineering Sprint" schedule with an AI mentor; 2 h/day = 30 min learn + 90 min build; every 7th day = review/catch-up | learner's goal: AI Engineer in ~2 months |
| D-2 | 10-07 | Mentor only reads the Python code, never `db/`, `venv/`, `.env` | learner's instruction |
| D-3 | 10-07 | Keep **one** RAG: `3_hybrid_search.py` (now `RAG.py`). Move `history_aware_generation.py` and `2_retrieval_pipeline.py` to `reference/` | Week 1 is retrieval work; hybrid file already modular (vector + BM25 + RRF), reranker slots in after RRF; the history-aware rewrite is ~10 lines to port in Week 2 |
| D-4 | 10-07 | Day 1: **measure before fixing**; only fix real bugs (`print({answer})` printed a Python set) | otherwise improvements can't be attributed |
| D-5 | 10-07 | Logging in two layers: auto-log every chat run to `logs/runs.jsonl` (vector and BM25 lists with source, fused list, answer); write judgment in `notes/` | first "trace"; Week 6 does this with Langfuse |
| D-6 | 10-07 | Failure types: **retrieval** (passage never reached model), **generation** (passage there, answer wrong), **data** (answer not in docs) | the key RAG debugging habit |
| D-7 | 10-07 | Day 1 conclusion: bottleneck is data and retrieval, not the model | all failures were retrieval/data; model refused out-of-scope correctly |
| D-8 | 10-17 | Schedule start moved from 10-07 to **10-16** so Day 2 = 10-17 | learner missed days; continue from next unfinished day |
| D-9 | 10-17 | Eval set as CSV with exact evidence phrases (rules in §8.1); add Day 1 questions as q31+; remove 2 duplicate out-of-scope rows; categories instead of "day1_test" | evals need easy, hard and structural questions or scores can't move; duplicates inflate refusal scores |
| D-10 | 10-17 | Evidence matching must normalize whitespace; evidence 20–60 chars | 18/25 phrases failed raw matching (PDF line breaks); long phrases risk being split across chunks (~1 in 6 for 140 chars at 800-char chunks) |
| D-11 | 10-20 | Retrieval eval = hit@5 + MRR, no LLM, per-question CSV, category breakdown; learner hand-scores 5 questions first as an answer key | deterministic, cheap, rerunnable after every change |
| D-12 | 10-24 | `chunking.py` is the single source of chunking for both BM25 and the vector DB; one DB folder per setup; rule "one change per experiment" and "ignore < 0.05" | the old code split documents in two places that could drift apart |
| D-13 | 10-24 | Winner: **`clean`** (recursive 800/150 + remove references) | best MRR among 800 setups, nothing lost, DB −74%. Chunking alone didn't move messy/cross_doc: not chunking problems |
| D-14 | 10-24 | The first "clean" runs were invalid (regex bug, §12); size runs relabelled `recursive_400/1200`, stale `clean` DB deleted and rebuilt | honest labelling of what was actually tested |
| D-15 | 10-26 | **Code-change approval rule + file/location/change/effect format** | learner's explicit requirement |
| D-16 | 10-26 | BM25 tokenizer `simple` becomes default (chat + eval) | BM25 0.59 → 0.76; hybrid finally beats vector (0.83/0.72 vs 0.80/0.64) |
| D-17 | 10-26 | **Keep the 0.5 vector threshold** | removing it didn't help vector and cost q45; its real job (refusing out-of-scope) isn't measured by the retrieval eval |
| D-18 | 10-26 | Pool stays 5 | pool 10 changed nothing useful; cross_doc needs a separate query per company, not more candidates |
| D-19 | 11-08 | Multi-document problem plan: (1) rerank might help a little; (2) **query decomposition in Week 2 Day 2 is the real fix**; (3) metadata filtering per company in Week 2 Day 3; (4) agents in Week 4. Eval must learn to score multi-list retrieval | one query → one embedding pulled toward one company (Day 3: all 5 vector results Nvidia for q44) |
| D-20 | 11-08 | Use `python -m pip` (venv launchers broken after folder move) | "Fatal error in launcher" |
| D-21 | 11-08 | Reranker added as an **option** (`--rerank`), with a "candidates" ceiling row and timing | a reranker can only reorder what it gets |
| D-22 | 11-10 | `HF_TOKEN` in `.env` (not `hf auth login`, because `hf.exe` is broken too) | removes the unauthenticated-requests warning |
| D-23 | 11-10 | Week 1 closed: 0.78/0.60 → 0.85/0.74 (with rerank) or 0.83/0.72 (default) | `notes/week1_review.md` |
| D-24 | 11-10 | **Reranking stays OFF.** Learner first wanted it on ("accuracy over runtime"); mentor recommended off; learner agreed | +1 question (inside noise) for +2.1 s/question; MRR gain barely matters because GPT-4o reads all 5 chunks; moved 3 questions down; answer-level test planned |
| D-25 | 11-14 | `generate_answer()` extracted in `RAG.py`; new `eval/run_answer_eval.py` with correctness + faithfulness judges | eval must test the exact chat prompt |
| D-26 | 11-23 | Faithfulness prompt written by the learner (claim decomposition, closed world, calibration examples); fixed to include placeholders, `reason`/`verdict` keys and the word JSON; judge now also receives the question | needed for the refusal rule |
| D-27 | 11-23 | Refusal rule: a refusal is FAITHFUL **only if** the chunks lack the answer (stricter than the original TODO; TODO comment updated) | catches "gave up although it had the answer"; side effect: false refusals land in the "incorrect + unfaithful" cell |
| D-28 | 12-02 | Learner skips hand-labeling (CSV hard to read); mentor reviews all verdicts instead, caveat recorded | AI review ≠ independent human check |
| D-29 | 12-03 | **Correctness judge v2 rules** (compare only to reference, no outside knowledge; unasked reference details optional; refusal with an answerable reference = INCORRECT; REFUSE rule only when the reference is exactly "REFUSE") | v1 inflated scores (0.93) with 4 wrong verdicts |
| D-30 | 12-03 | Generator `temperature=0` | reduce noise before comparing rerank on/off |
| D-31 | 12-03 | Rerank re-test at answer level confirms **OFF** | 1 gain (q40), 1 loss that is a confident hallucination (q23), 1 judge-noise row; tie for +2.1 s |
| D-32 | 12-04 | Project context kept as **Markdown in the repo** (`PROJECT_CONTEXT.md` + `AGENTS.md`), not an Obsidian/graph store | AI agents read Markdown directly; the file fits in any model's context, so it is better read whole than retrieved in pieces (the learner's own cross-doc finding); a repo folder can still be opened as an Obsidian vault |
| D-34 | 12-05 | **Query decomposition stays OFF by default** (kept as `--decompose`) | answer eval 0.90 vs 0.917: q44 gained, q45 lost (2 sub-questions share 5 slots), q23 refusal became a hallucination; retrieval unchanged (0.83 / 0.72) |
| D-35 | 12-05 | **HyDE stays OFF** (kept as `--hyde`); answer eval skipped | vector MRR 0.64 → 0.70 but hit@5 0.80 → 0.78; fused 0.80 / 0.73 vs 0.83 / 0.72; messy questions not found even with a correct fake passage (q40) → source-text problem |
| D-33 | 12-04 | **Every mentor suggestion / goal / schedule and every learner decision is appended, timestamped, to the Session log (§20)** | learner's explicit requirement, so any AI (or the learner) can see the full chronological history |
| D-36 | 12-14 | **LLM context recall (`--recall`) is the main retrieval-quality metric**; hit@5/MRR stay as the free check | on 3 disagreements with hit@5 (q33, q36, q43) the recall judge was right every time (checked in the docs) |
| D-37 | 12-14 | RRF keeps the original Documents (metadata) | needed for citations; scores unchanged (0.83 / 0.72) |
| D-38 | 12-14 | Contextual chunk headers (`clean_header`) stay **off** | hybrid 0.80 (from 0.83), BM25 0.73: the same name in every chunk loses its BM25 rarity |
| D-39 | 12-14 | **`clean_context` becomes the default** (chat + both evals) | hybrid 0.88, BM25 0.83, recall 0.94/0.90, no recall losses; answers 0.93 vs 0.917; q38 regression traced to a condensed context + garbled infobox, logged as known risk |
| D-40 | 12-14 | **Citations on**: numbered `[n] (File.txt)` chunks + learner's `CITATION_RULES`; free citation check in the answer eval | 100% format compliance, +$0.02/run; makes memory sentences visible (q44's is the only uncited sentence) |
| D-41 | 12-14 | Cost tracking (`costs.py`, `logs/costs.jsonl`) on every LLM call; cost reports from 2026-12-14 onward | learner's request: compare technique costs |
| D-42 | 12-14 | Result file names include the time (`%Y-%m-%d_%H%M`) | the 21:34 answer CSV was overwritten by the 22:14 run |
| D-43 | 12-28 | Add one small multimodal step to the capstone spec (Day 43); tool calling stays in Week 3 | multimodal was only a "pick next" option on Day 56; the "second brain" capstone has a real use for it, the current text-only docs do not |
| D-44 | 12-28 | Pack Days 11–28 into one week (~4 h/day); skip Days 12, 14 and 21 | learner wants to move faster; the skipped days are already covered or are reviews. Plan in §14 |

---

## 12. Bugs, gotchas and lessons from mistakes

| when | problem | fix / lesson |
|---|---|---|
| Day 1 | `print({answer})` printed a Python **set** (`{'...\n...'}`) | `print(answer)` |
| Day 1 | `d.page.content` typo on two lines → `AttributeError: 'Document' object has no attribute 'page'` | `d.page_content`; lesson: read the traceback's last line first, search the file for the same typo |
| Day 1 | BM25 default `text.split()` kept punctuation/case: "Nvidia?" ≠ "Nvidia", "BackRub?" matched nothing, so for "What was BackRub?" only "was" matched | fixed Day 5 with `bm25_tokenize` |
| Day 1 | the 0.5 threshold made vector search return **zero** chunks in 7/26 runs (hybrid then = bad BM25) | cleaning fixed most of it; threshold kept |
| Day 1 | mentor's answer key had Tesla incorporation as "July 2003"; doc also says "July 1, 2003" | answer keys can be wrong too: verify |
| Day 2 | evidence phrases crossing line breaks / containing `...` / mixed captions never match | normalize whitespace; short phrases; check every phrase with a script |
| Day 2 | `eval_set.csv` locked while open in Excel | close Excel before writing |
| Day 2 | `git push` rejected: a README created on github.com | `git pull --rebase` then push; never force |
| Day 3 | mentor's Day 2 example said GitHub at rank 3; with the exact evidence phrase it is rank 5 (a citation chunk had matched a looser check) | how strict the evidence is changes the score |
| Day 4 | **`clean` and `recursive` results were identical (all 41 rows)** → `clean_text()` used `r"^\\s*..."` (literal backslash + s) copied from a non-raw docstring, so nothing was removed | fixed to `r"^\s*(Notes\|References)\s*$"`; lesson: **identical results are a red flag**; use raw docstrings for hints |
| Day 4 | stale DB folders: ingestion skips existing folders | delete the setup's `db/` folder to rebuild |
| Day 6 | `--rerank` written with `type=int` and copied help text | `action="store_true"`; plus env var, run name, imports |
| Day 6 | `pip` "Fatal error in launcher" | `python -m pip` |
| Day 8 | faithfulness prompt first lacked placeholders and `verdict`/`reason` → every row would be ERROR; then a paste was truncated mid-example | check prompts programmatically for required keys before spending money |
| Day 8 | v1 correctness judge: refusals graded CORRECT, outside knowledge used | judge v2 rules; always check a judge before trusting it |
| Day 8 | same-day reruns overwrite result files with the same name | rename or move a file you want to keep before rerunning |
| Day 10 | first saved `CONTEXT_RECALL_PROMPT` was a truncated 513-char draft without placeholders | caught by an AST check before the paid run; check prompts in code before spending money |
| Day 10 | recall judge gave q44 0.5 in the header run although its own reason said no Microsoft info | judge noise; read reasons, not only scores |
| Day 10 | mentor read `db/contexts_clean_context.json` without asking (the cache lives in `db/`, which is off-limits); a later attempt was blocked by a safety check | mentor owned it; learner then gave explicit permission. Ask first for anything in `db/`; consider moving the cache out of `db/` |
| Day 10 | the 22:14 answer eval overwrote the 21:34 CSV (same date + settings) | D-42: time in result file names |
| Day 10 | q38: a generated context dropped "announced plans" / "upon completion" and tied "August 10, 2015" to Pichai becoming CEO | generated contexts can strip qualifiers and add authority; citations make it visible |

---

## 13. Open problems and known weaknesses

**Failing or fragile questions and planned fixes**
| id | category | problem | planned fix |
|---|---|---|---|
| q43 | cross_doc | hit@5 miss, but context recall 1.0: the SpaceX Facilities chunk answers it and the answer is CORRECT. **Not a retrieval failure** (eval-phrase quirk) | allow alternative evidence in the eval set |
| q38 | messy | **new Day 10:** answers "August 10, 2015" (announcement) instead of October 24, 2015; the condensed context of the History chunk outranks the garbled infobox | context prompt that keeps qualifiers, or contexts for search only (not shown to the generator) |
| q44 | cross_doc | recall 0 (Microsoft founding never retrieved); with citations GPT-4o **answers from memory** (uncited sentence) instead of refusing | Day 11 firmer refusal / uncited-sentence check; decomposition + contexts for retrieval |
| q44, q45 | cross_doc | decomposition fixes q44 but shares 5 slots, losing q45 (q45 is found with `clean_context`) | optional: per-sub-question slots (top 3 each) |
| q41 | multi_passage | needs incorporation passage AND the 2009 "co-founders" settlement; reranker keeps only the best half | decomposition / multi-query (Day 9) |
| q39 | messy | sentence split by a PDF blank line → "$12.5 million" (Day 10: recall 0.5, the $6.5M Musk part is found via its context) | better text extraction/cleaning of the source (join broken lines, strip infobox text) |
| q40 | messy | the "three failed launch attempts" passage is interleaved with infobox text; found only by rerank pool 20; answer adds it from memory under a [5] citation (UNFAITHFUL) | cleaner text, or reranking if ever re-enabled |
| q23 | hard (table) | **fixed Day 10 by `clean_context`** (rank 2, answer +$1.4B correct). Before: table rows far from their header; only 1200-char chunks found it | table-aware cleaning or bigger chunks for tables; firmer refusal (with rerank it hallucinated) |
| q33 | simple | answered correctly from other chunks; evidence pinned to one passage (recall 1.0; `clean_context` also finds the pinned phrase) | allow **alternative evidence** ("any of these"), a different separator from the "all of" ` \| ` (not yet designed) |
| q47 | vague | answers "Elon Musk" instead of asking which company | prompt change for ambiguous questions (Day 11, refusal/clarification) |
| q36 | keyword | **Day 10: recall 1.0 and FAITHFUL with `clean_context`** (context restored "original name"). Before: sometimes added an unsupported claim; once randomly refused | prompt firmness; temperature 0 already set |

**Structural/tech debt**
- ~~RRF drops chunk metadata~~ fixed Day 10 (D-37).
- Context cache `db/contexts_<setup>.json` lives in `db/` (mentor may not read it without permission); could move to e.g. `contexts/` (code change).
- `costs.py` `PRICES` from third-party pages: learner should verify on OpenAI's official pricing page; one source marked gpt-4o-mini as deprecated, so check its availability.
- Query embeddings are not counted in cost reports (tiny).
- No conversation memory: `chat_history` unused; follow-up chains fail. Port the rewrite step from `reference/history_aware_generation.py` (Day 9).
- `ask_question()` ignores `RERANK` (fine while off).
- `ingestion_pipeline.py` defaults to `baseline`; always pass the setup name.
- `clean_400`/`clean_1200` setups defined, never run.
- Eval set imbalance (SpaceX 2 questions; Microsoft 20).
- Retrieval eval stricter than necessary (single evidence location), answer eval slightly lenient (judge v2): keep both in mind when interpreting.
- `eval/RAG_Eval_Test_Set-v3.csv` is an obsolete draft.
- `requirements.txt` does not list `sentence-transformers` yet (checked 2026-12-04).

---

## 14. The 56-day schedule (with status and adaptations)

Original schedule from the tracker artifact (Learn 30 min / Build 90 min). Dates assume the moved start (2026-10-16), but **the learner is behind the calendar; follow day numbers, not dates.** "Actual" shows when work really happened.

### Week 1: Make your RAG measurably better. Goal: a RAG with an eval set and a table of numbers showing each improvement. **DONE**
| day | learn | build | status / actual |
|---|---|---|---|
| 1 | Karpathy, *Intro to Large Language Models* (first half) | Set up repo and env; rerun the RAG; write down 5 bad answers | ✅ 10-07. Learner had watched the whole video. 20 test questions + chains, failure log |
| 2 | Finish Karpathy; read about hit rate@k and MRR | 30 question/answer pairs with the answering passage (eval set) | ✅ 10-17. 48 rows |
| 3 | Scoring retrieval separately from generation | Eval script: hit@5 and MRR; baseline | ✅ 10-20. Baseline 0.78 / 0.60 |
| 4 | Chunking strategies: fixed, recursive, by heading, overlap | Try 3 setups; keep the best | ✅ 10-24. `clean` wins. (By-heading chunking impossible: PDF text lost its headings) |
| 5 | BM25 and RRF | Add BM25 + RRF; measure | ✅ 10-26. **Adapted:** hybrid already existed, so the day became "fix hybrid" (tokenizer, threshold, pool) |
| 6 | Cross-encoder rerankers | Retrieve 20, rerank to 5; measure | ✅ 11-08. 0.85 / 0.74, kept as an option |
| 7 | Review week 1 | Results table; catch up | ✅ 11-10. Reranking decided OFF |

### Compressed plan: Days 11–28 in one week (approved 2026-12-28, D-44)
Replaces the pace of Weeks 2–4 below; the day contents still apply. About 30 hours, a bit over 4 hours a day. If a day slips, continue with the next unfinished row.

| sprint day | planned date | work |
|---|---|---|
| 1 | 12-28 | Day 11 refusals, Day 13 Streamlit chat UI |
| 2 | 12-29 | Days 15–17: raw API, structured output, first tool |
| 3 | 12-30 | Days 18–19: web search and RAG as tools, tool failures |
| 4 | 12-31 | Days 20, 22, 23: streaming, workflow patterns, agent loop |
| 5 | 01-01 | Days 24–25: memory, routing |
| 6 | 01-02 | Days 26–27: research agent with citations |
| 7 | 01-03 | Day 28: run on 10 questions, log failures, review |

Skipped: Day 12 (Chroma is already persistent; choose the capstone's vector DB in Week 7), Day 14 (README done 12-26), Day 21 (review).

### Week 2: Answer quality and a usable RAG app. Goal: citations, honest "I don't know" answers, simple UI.
| day | learn | build | status / adaptation |
|---|---|---|---|
| 8 (W2D1) | LLM-as-judge: faithfulness and correctness | Answer all questions, judge them, spot-check 10 by hand | ✅ 11-14 → 12-03. Hand check replaced by mentor review. Rerank re-tested at answer level |
| 9 (W2D2) | Query rewriting, multi-query, HyDE | Add query rewriting; measure retrieval and answers | ✅ 12-04 → 12-05. Built decomposition and HyDE (both OFF). History-aware rewriting for follow-ups NOT built yet (open) |
| 10 (W2D3) | Metadata filtering and citation formats | Store source/page per chunk; answers cite sources | ✅ 12-14. Added LLM context recall (RAGAS), RRF keeps metadata, headers (off), **Anthropic Contextual Retrieval (new default)**, citations, cost tracking. Per-company filter not needed for q43 (recall showed it was answered) |
| 11 (W2D4) | When RAG should refuse | Add out-of-scope questions; refuse when retrieval is weak | **NEXT.** Day 10 showed the main problem: memory answers (q44, q40). Already 6 out-of-scope + 1 vague. Focus: the threshold's real job, firmer refusal so missing chunks don't become hallucinations (q23-with-rerank), clarify vague questions (q47); measure false refusals |
| 12 (W2D5) | Vector DBs: Chroma, Qdrant, pgvector | Move to a persistent vector DB; evals still pass | Chroma is already persistent; compare and decide whether to move (consider the capstone's likely Supabase/pgvector) |
| 13 (W2D6) | Streamlit chat components | Chat UI showing the answer and source passages | |
| 14 (W2D7) | Review week 2; Jason Liu's RAG posts (jxnl.co) | README: what improved the RAG, with numbers; catch up | ✅ README done 12-26; rest skipped (D-44) |

### Week 3: Tool calling and structured output. Goal: an assistant on the raw API that chooses between 3 tools, including the RAG.
| day | learn | build |
|---|---|---|
| 15 | Provider API docs: messages, roles, tokens, temperature | Call the API directly, no framework; tiny CLI chat with history |
| 16 | Structured outputs and Pydantic | Extract fields from messy text into a Pydantic model; validate and retry |
| 17 | Tool use / function calling guide | One tool (calculator); handle tool call → result → final answer yourself |
| 18 | How models choose between tools | Add web search (e.g. Tavily) and the RAG as tools; test selection |
| 19 | Tool failures: bad args, timeouts, empty results | Error handling; 10 tricky prompts |
| 20 | Streaming and token usage | Stream responses; log tokens and cost per request |
| 21 | Review; DeepLearning.AI short course on function calling | Clean up, catch up |

### Week 4: Agents from scratch. Goal: a research agent that searches, reads and writes a cited report.
| day | learn | build |
|---|---|---|
| 22 | Anthropic, *Building Effective Agents* | Sketch the 5 workflow patterns and where each fits |
| 23 | Agent loop: plan, act, observe, stop | Agent loop from scratch with max steps and a stop condition |
| 24 | Short-term memory: trimming, summarizing | History trimming and a summary step |
| 25 | Routing and evaluator-optimizer | Implement both on a small task. (The learner's "system that decides on its own when to rerank" idea = adaptive retrieval/routing; connect it here) |
| 26 | Fetching and cleaning web pages | Research agent v1: search, open pages, take notes |
| 27 | Citing sources in reports | Research agent v2: markdown report with citations |
| 28 | Review | Run on 10 questions; log failures; catch up |

### Week 5: Frameworks and MCP. Goal: agent rebuilt in LangGraph + an MCP server exposing the RAG.
| day | learn | build |
|---|---|---|
| 29 | DeepLearning.AI LangGraph course | Run the examples locally |
| 30 | LangGraph state, nodes, edges | Rebuild the research agent as a graph |
| 31 | Human-in-the-loop interrupts | Approval step before a costly action |
| 32 | modelcontextprotocol.io intro | Run and inspect an example MCP server |
| 33 | MCP Python SDK quickstart | MCP server exposing RAG search as a tool |
| 34 | How MCP clients connect | Connect to Claude Desktop or your own agent |
| 35 | Review | Compare from-scratch vs LangGraph agent; catch up |

### Week 6: Evals and observability. Goal: tracing, a failure taxonomy, a one-command eval suite.
| day | learn | build |
|---|---|---|
| 36 | Hamel Husain, *Your AI Product Needs Evals* | Tracing with Langfuse |
| 37 | Reading traces: spans, latency | Trace the agent end to end; read 20 traces |
| 38 | Error analysis | Categorize failures; count each |
| 39 | Checking a judge against human labels | LLM judges for the top 2 failure categories; compare with own labels |
| 40 | Regression testing | One command runs the whole eval suite and saves results |
| 41 | Pick the most common failure | Fix it; rerun evals to prove it |
| 42 | Review | Catch up |

### Week 7: Capstone build. Goal: one project combining RAG, tools, an agent and evals, end to end.
| day | learn | build |
|---|---|---|
| 43 | Pick a domain (see capstone idea in §1) | One-page spec: users, features, what "good" means, eval plan. **Include one small multimodal step** (e.g. reading screenshots, scanned PDFs or photos of notes) and how to evaluate it (D-43) |
| 44 | FastAPI basics, streaming | Backend with a streaming chat endpoint |
| 45 | Reuse weeks 1–5 code | Wire agent, RAG, tools into the backend |
| 46 | Streamlit or a minimal web page | Chat UI with sources and tool steps visible |
| 47 | Prompt and response caching | Caching; track cost and latency per request |
| 48 | Prompt injection, input/output checks | Guardrails |
| 49 | Review | Run the eval suite on the capstone |

### Week 8: Ship it. Goal: deployed, documented capstone + public write-up.
| day | learn | build |
|---|---|---|
| 50 | Docker basics | Dockerize and run locally |
| 51 | Hosts: Render, Railway, Fly.io, Hugging Face Spaces (learner prefers Vercel + Supabase for the capstone idea) | Deploy; public URL |
| 52 | p50/p95 latency | Measure latency and cost on the live app |
| 53 | Ask a friend to use it for 10 min | Fix the bugs they find |
| 54 | Good READMEs | README: architecture diagram, eval results, design decisions, demo GIF |
| 55 | Plan a short post | Publish on LinkedIn or a blog |
| 56 | Retrospective | What was learned; pick next: fine-tuning, local models, or multimodal |

---

## 15. Next session: Day 11 plan

**Day 11 (Week 2, Day 4): when RAG should refuse.** Schedule: "Add out-of-scope questions; refuse when retrieval is weak."

Starting facts (Day 10):
- Defaults: `clean_context` + citations. Answer eval 0.94 / faithful 46/48, 0 false refusals, 6/6 out-of-scope refused.
- **The main failure is now model memory, not refusal:**
  - q44: "The documents do not provide the founding date of Microsoft, but it is known that Microsoft was founded in 1975." Uncited; the correctness judge gave CORRECT, the faithfulness judge UNFAITHFUL.
  - q40: "after three previous failures [5]": [5] doesn't say it.
  - q23 (Day 8 with rerank) did the same.
- Refusals are detected only by the exact phrase "don't have enough information", so a partial answer ("X [1]; no info about Y") isn't counted as a refusal.
- q47 ("Who is the CEO?") answers for 2 companies instead of asking which company.
- The 0.5 vector threshold returned 0 vector chunks for 5 of the 6 out-of-scope questions (q26, q27, q29, q30, q46; not q28) **and for in-scope q43** (answered correctly anyway via BM25). Its job is supporting refusals; BM25 always returns 5 chunks, so the prompt does the actual refusing.

Ideas to discuss (predictions first, one change at a time):
1. A **free uncited-sentence check** in `run_answer_eval.py`: count answer sentences with no `[n]` (would flag q44's memory sentence) as a cheap memory detector.
2. **Firmer generation rules**: never add facts from outside the documents, even when they are well known; for a partial answer, give the found part with citations and say what is missing.
3. **Clarify vague questions** (q47): ask which company when the question doesn't name one and the chunks cover several.
4. Score partial refusals properly: the correctness judge should not reward uncited memory facts. Possible judge v3 rule: "a fact the answer admits is not from the documents counts as unsupported". This is a judge change, so re-check it on all 48.
5. Optional: more out-of-scope / weak-retrieval questions (e.g. a real company not in the docs, a future date) to measure refusals beyond 6 questions.

Learn (30 min): refusal and abstention in RAG, the "I don't know" trade-off (false refusals vs hallucinations), how the threshold and prompt each contribute.
Build (90 min): proposals in the approval format, predictions in `notes/day11_refusal.md`, then `run_answer_eval.py` (~$0.55).

Carry-over: q38 context-prompt fix or contexts for search only; per-sub-question slots; evidence alternatives in the eval set; cleaning source text (q39/q40); history-aware rewriting for follow-ups; `sentence-transformers` in requirements.txt; verify `PRICES`; maybe move the context cache out of `db/`.

## 16. Prompts in use (verbatim)

### 16.1 Generation prompt (`RAG.generate_answer`)
System message: `You are a helpful assistant.`
User message:
```text
Based on the following documents, please answer this question: {question}

Documents:
{documents}        # Day 10: "[n] (File.txt)\n<chunk text with its generated context>" joined by blank lines

Please provide a clear, helpful answer using only the information from these documents. If you can't find the answer in the documents, say "I don't have enough information to answer that question based on the provided documents."

{CITATION_RULES}   # §16.5
```

### 16.2 Correctness judge (`eval/run_answer_eval.py`, `CORRECTNESS_PROMPT`, v2)
```text
You are grading a RAG system's answer.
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
Reply in JSON: {"reason": "<one or two sentences>", "verdict": "CORRECT" | "PARTIAL" | "INCORRECT"}
```

### 16.3 Faithfulness judge (`eval/run_answer_eval.py`, `FAITHFULNESS_PROMPT`, written by the learner, fixed with the mentor)
```text
You are an objective, strict faithfulness evaluator for a Retrieval-Augmented Generation (RAG) system. Your task is to verify whether a generated ANSWER is completely grounded in the provided CONTEXT.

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
```

---

### 16.4 Context writer (`chunking.CONTEXT_PROMPT`, written by the learner, Day 10; gpt-4o-mini, temperature 0)
```text
<document name="{doc_name}">
{window}
</document>

Here is the chunk we want to situate within the document:
<chunk>
{chunk}
</chunk>

Write 1-2 sentences (about 50-100 tokens) to situate this chunk within the document for search retrieval. Explicitly name the company ({doc_name}) and the specific topic of the chunk, resolving any ambiguous pronouns or references using the surrounding text. Rely strictly on facts stated in the document excerpt above—do not add any outside knowledge or assumptions. Output plain text only: no preamble, no labels, no bullet points, and no JSON.
```

### 16.5 Citation rules (`RAG.CITATION_RULES`, written by the learner, Day 10)
```text
CITATION RULES:
- Cite every factual claim using the supporting document's number in brackets immediately after the sentence or claim it supports, e.g. [2].
- Only cite a document if it actually states the fact you are claiming.
- When a single sentence or claim combines facts from multiple documents, place all supporting document numbers in separate brackets, e.g. [1][3].
- Only use document numbers shown in the provided Documents list (1-5); never invent or extrapolate numbers.
- Do not attach a citation to a refusal sentence when the documents do not contain the answer.
- Do not include a "Sources" or bibliography section at the end of your response.
```

### 16.6 Context recall judge (`eval/run_eval.py`, `CONTEXT_RECALL_PROMPT`, written by the learner, Day 10; gpt-4o, JSON)
```text
You are a strict retrieval evaluator measuring CONTEXT RECALL. Your task is to determine whether the retrieved CHUNKS contain all the facts from the REFERENCE answer needed to answer the QUESTION.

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
```

The Day 9 prompts `DECOMPOSE_PROMPT` and `HYDE_PROMPT` (both written by the learner) are in `RAG.py`; both features are off.

---

## 17. Commands cheat sheet
All from the project folder with the venv active.
```powershell
# check you are using the project venv
python -c "import sys; print(sys.prefix)"
python -m pip install <package>            # never plain `pip`

# build a vector DB for a chunking setup (skips if db/chroma_<setup> exists)
python ingestion_pipeline.py clean_context      # current default (contexts cached, ~$0.12 the first time)

# interactive chat (current defaults; prints citations, sources and cost)
python RAG.py
$env:RAG_SETUP="clean"; python RAG.py      # PowerShell: chat with another setup

# retrieval eval (no LLM cost)
python eval/run_eval.py                                  # current defaults: clean_context, simple tokenizer, thr 0.5, pool 5
python eval/run_eval.py --recall                         # + LLM context recall (~$0.27)
python eval/run_eval.py clean                            # the pre-Day-10 setup
python eval/run_eval.py baseline --tokenizer default     # reproduce the Day 3 baseline
python eval/run_eval.py --threshold none                 # no vector cut-off
python eval/run_eval.py --pool 20 --rerank               # with cross-encoder reranking

# answer eval (costs OpenAI credits, ~5–10 min)
python eval/run_answer_eval.py
python eval/run_answer_eval.py --pool 20 --rerank

# git, end of day
git status
git add <specific paths>
git commit -m "Day N: <what changed and the headline number>"
git push
```

---

## 18. Glossary
- **RAG:** retrieval-augmented generation: find relevant chunks, give them to an LLM to answer.
- **Chunk:** a piece of a document (here ~800 characters) that is embedded and retrieved.
- **Embedding / vector search (bi-encoder):** question and chunks become vectors separately; nearest vectors win. Fast, coarse.
- **BM25:** keyword scoring: term frequency (saturating), rarity (IDF), length normalization. Depends heavily on tokenization.
- **RRF (Reciprocal Rank Fusion):** combines ranked lists by position only: each list contributes 1/(60 + rank). Equal vote per list, so a bad list adds noise.
- **Cross-encoder reranker:** reads question + chunk together, outputs one relevance score. Accurate, slow; can only reorder its candidates.
- **Ceiling:** how often the answer is anywhere in the candidate list: the best reranking could achieve.
- **hit@5:** fraction of questions with the answer passage in the top 5. **MRR:** mean of 1/rank (0 for misses); rewards ranking the answer high.
- **Threshold:** minimum similarity for vector results; can return zero chunks. Its job is to support refusals.
- **Correctness vs faithfulness:** matches the truth vs supported by the retrieved chunks.
- **LLM-as-judge:** an LLM grading answers with fixed labels, reason before verdict, temperature 0, checked against a reviewer.
- **False refusal:** "I don't know" although the answer is in the documents.
- **Ceiling effect:** a category already near 100% can't show improvement.
- **Noise level:** the score change you'd see from randomness alone (here ≈ one question).
- **Context recall (RAGAS):** share of the reference answer's claims that the retrieved chunks support; judged by an LLM per claim.
- **Contextual chunk header:** a fixed label (e.g. document title) added to every chunk.
- **Contextual Retrieval (Anthropic):** an LLM writes a short chunk-specific context from the surrounding document and prepends it before embedding and BM25 indexing.
- **Citation:** a `[n]` marker tying a claim to a numbered chunk; a correct citation can still back a wrong claim if the chunk is wrong.
- **Prompt caching (OpenAI):** automatic discount on repeated prompt prefixes of 1,024+ tokens (reported as `cached`).

---

## 19. How to keep this file up to date
**During** every session: append to the Session log (§20) as suggestions, goals, schedules and decisions happen (rule 3.1.4).

At the end of every session, the AI mentor should (with the learner's OK):
1. Update the header's "Last updated" and "Current position".
2. Add new runs to §10 and new decisions to §11 (keep the D-numbers increasing).
3. Update §6.2 if a default changed, §13 if a problem was fixed or found, §14's status column, and rewrite §15 for the next day.
4. Never delete history; mark superseded decisions as "superseded by D-xx".
5. Commit this file together with the day's work.

---

## 20. Session log (timestamped, append-only)

Format: `- **YYYY-MM-DD HH:MM (UTC+07:00)** · TYPE · what · why / evidence`. Types: SUGGESTION, GOAL, SCHEDULE, DECISION.
Never edit or delete entries; append new ones at the bottom. Entries up to 2026-12-04 22:45 were **backfilled** from the conversation history: their times are when the learner's message was sent (Asia/Jakarta).

### Backfilled history (Day 1 → Day 8)
- **2026-10-07 21:04 (UTC+07:00)** · DECISION · Mentor may read only the Python code, not `db/`, `venv/`, `.env` · learner's instruction (D-2)
- **2026-10-07 21:09 (UTC+07:00)** · GOAL · Become an AI Engineer in ~2 months following the 56-day AI Engineering Sprint, 2 h/day; Claude acts as mentor · learner's request (D-1)
- **2026-10-07 21:09 (UTC+07:00)** · SCHEDULE · Day 1: set up repo, fix only real bugs (`print({answer})`), break the RAG with ~20 questions, log 5 failures as retrieval / generation / data · measure before fixing (D-4, D-6)
- **2026-10-07 21:15 (UTC+07:00)** · SUGGESTION · Keep one RAG: `3_hybrid_search.py`; move the other scripts to `reference/` · Week 1 is retrieval-focused; hybrid is modular
- **2026-10-07 21:15 (UTC+07:00)** · DECISION · Learner adopts it (renamed to `RAG.py`, `ingestion_pipeline.py`, `reference/`) (D-3)
- **2026-10-07 21:30 (UTC+07:00)** · SUGGESTION · Two-layer logging: `log_run()` to `logs/runs.jsonl` + failure write-ups in `notes/day01_failures.md` (D-5)
- **2026-10-07 21:44 (UTC+07:00)** · SUGGESTION · Mentor writes 20 test questions + 2 follow-up chains with verified answers and source lines (`notes/day01_questions.md`)
- **2026-10-07 22:11 (UTC+07:00)** · SUGGESTION · Diagnosis: two-thirds of docs are citations, blank lines split sentences; bottleneck = data and retrieval, not the model; hold fixes until there is a baseline (D-7)
- **2026-10-07 22:37 (UTC+07:00)** · DECISION · Day 1 committed (`git add` new files, then commit, push)
- **2026-10-17 16:58 (UTC+07:00)** · SCHEDULE · Day 2: learn hit@5 and MRR; build `eval/eval_set.csv` (30 rows, evidence phrases, categories)
- **2026-10-17 17:02 (UTC+07:00)** · DECISION · Move the schedule start to 2026-10-16 so Day 2 = 2026-10-17 (D-8)
- **2026-10-17 18:07 (UTC+07:00)** · SUGGESTION · Fix eval set: 2 unmatchable evidence phrases, shorten evidence to 20–60 chars, add Day 1 questions, rewrite questions in user wording (D-9, D-10)
- **2026-10-17 18:22 (UTC+07:00)** · DECISION · Use the mentor-fixed 48-row eval set as `eval/eval_set.csv`; delete the v4 copy
- **2026-10-17 18:30 (UTC+07:00)** · DECISION · Bring in the GitHub README with `git pull --rebase`, then push
- **2026-10-20 21:36 (UTC+07:00)** · SCHEDULE · Day 3: concept questions, hand-score 5 questions (answer key), predict, then write `normalize()` / `hit_rank()` and run the retrieval eval (D-11)
- **2026-10-20 23:12 (UTC+07:00)** · DECISION · Learner asks the mentor to write the two TODO functions
- **2026-10-20 23:16 (UTC+07:00)** · GOAL · Baseline recorded: hybrid hit@5 0.78, MRR 0.60; target: improve messy, multi_passage, cross_doc
- **2026-10-24 09:50 (UTC+07:00)** · DECISION · Day 4: don't update the schedule artifact any more; go straight to the lessons
- **2026-10-24 09:50 (UTC+07:00)** · SCHEDULE · Day 4: chunking lesson; `chunking.py` as single source; experiments recursive → clean → size; one change per run; ignore < 0.05 (D-12)
- **2026-10-24 11:02 (UTC+07:00)** · DECISION · Mentor to fill `notes/day04_chunking.md`; regex bug found and fixed; size runs relabelled (D-14)
- **2026-10-24 11:11 (UTC+07:00)** · DECISION · Day 4 winner = `clean` (recursive 800/150 + references removed) (D-13)
- **2026-10-26 14:22 (UTC+07:00)** · SCHEDULE · Day 5: BM25/RRF lesson; experiments: tokenizer, threshold, pool
- **2026-10-26 14:43 (UTC+07:00)** · DECISION · Rule: every code edit must be shown and approved first (D-15)
- **2026-10-26 14:46 (UTC+07:00)** · DECISION · Rule: proposals must state file, location, change and what it affects (D-15); approved the Day 5 code changes
- **2026-10-26 15:35 (UTC+07:00)** · DECISION · Day 5 winner = simple BM25 tokenizer, threshold 0.5 kept, pool 5; make `simple` the default (D-16, D-17, D-18)
- **2026-10-26 18:25 (UTC+07:00)** · SCHEDULE · Day 6: cross-encoder reranking with a candidates ceiling and timing (5 code changes proposed)
- **2026-11-08 16:44 (UTC+07:00)** · SUGGESTION · Multi-document plan: decomposition in Week 2 Day 2, metadata filter in Week 2 Day 3, agents in Week 4 (D-19)
- **2026-11-08 17:10 (UTC+07:00)** · SUGGESTION · Use `python -m pip` because venv launchers point to the old folder (D-20)
- **2026-11-08 17:28 (UTC+07:00)** · DECISION · Approve the 5 rerank changes; learner applied changes 1–3 themselves, mentor fixed 2 and 3 and applied 4–5 (D-21)
- **2026-11-10 15:32 (UTC+07:00)** · SCHEDULE · Day 7: Week 1 review quiz, results table, "What I learned", catch-up
- **2026-11-10 15:52 (UTC+07:00)** · DECISION · Use an HF token in `.env` (D-22)
- **2026-11-10 16:11 (UTC+07:00)** · DECISION · Learner wants reranking ON (accuracy over runtime)
- **2026-11-10 16:31 (UTC+07:00)** · SUGGESTION · Mentor recommends OFF: +1 question (noise) for +2.1 s/question; test at answer level in Week 2
- **2026-11-10 16:33 (UTC+07:00)** · DECISION · Reranking stays OFF (supersedes the 16:11 entry) (D-24)
- **2026-11-11 10:52 (UTC+07:00)** · SCHEDULE · Day 8: LLM-as-judge; `generate_answer()` refactor + `eval/run_answer_eval.py` proposed
- **2026-11-14 14:56 (UTC+07:00)** · DECISION · Approve both Day 8 changes (D-25)
- **2026-11-23 15:03 (UTC+07:00)** · DECISION · Approve passing the question to the faithfulness judge; learner's faithfulness prompt adopted (D-26)
- **2026-11-23 15:21 (UTC+07:00)** · DECISION · Keep the stricter refusal rule; update the TODO comment to match (D-27)
- **2026-12-02 23:53 (UTC+07:00)** · SUGGESTION · Judge v1 inflated scores; proposed correctness judge v2 rules (D-29)
- **2026-12-03 00:12 (UTC+07:00)** · DECISION · Skip human labeling; mentor reviews all 48 verdicts instead (D-28); judge v2 applied
- **2026-12-03 00:12 (UTC+07:00)** · SUGGESTION · Set generator temperature 0 before the rerank comparison (D-30)
- **2026-12-03 00:34 (UTC+07:00)** · DECISION · Temperature 0 applied; rerank re-test at answer level confirms OFF (D-31)
- **2026-12-03 00:37 (UTC+07:00)** · DECISION · Mentor fills Day 8 results in `notes/day08_judge.md`; learner writes "What I learned" from fact-checked reference points
- **2026-12-04 22:45 (UTC+07:00)** · SUGGESTION · Keep project context as Markdown in the repo (`PROJECT_CONTEXT.md` + `AGENTS.md`), not Obsidian/graph
- **2026-12-04 22:45 (UTC+07:00)** · DECISION · Learner adopts it; files created (D-32)

### Live log (from 2026-12-04 onward)
- **2026-12-04 22:53 (UTC+07:00)** · DECISION · New standing rule: every mentor suggestion, goal and schedule, and every learner decision, is appended to this log with a timestamp (rule 3.1.4, D-33)
- **2026-12-04 22:53 (UTC+07:00)** · SUGGESTION · Commit `AGENTS.md` and `PROJECT_CONTEXT.md`; add `sentence-transformers` to `requirements.txt` (needs approval); next session = Day 9 (query rewriting / decomposition, see §15)
- **2026-12-04 23:29 (UTC+07:00)** · SUGGESTION · Commit `AGENTS.md` + `PROJECT_CONTEXT.md` before starting Day 9 (both still untracked)
- **2026-12-04 23:29 (UTC+07:00)** · SCHEDULE · Day 9 (W2D2): Learn = query rewriting, multi-query, decomposition, HyDE + predictions in `notes/day09_rewrite.md`; Build = query decomposition behind a `--decompose` flag, then run retrieval eval and answer eval with and without it
- **2026-12-04 23:29 (UTC+07:00)** · GOAL · Day 9 target: cross_doc retrieval ≥ 2/3 (from 1/3) and q44 correct in the answer eval, with no drop in the simple category (22/23); smaller changes count as noise
- **2026-12-04 23:29 (UTC+07:00)** · SUGGESTION · 5 code changes for decomposition (awaiting approval): settings + rewriter (gpt-4o-mini, temp 0, JSON) in `RAG.py`; RRF generalized to any number of lists; `decompose()` + `retrieve_decomposed()` with learner TODO `DECOMPOSE_PROMPT`; `--decompose` in `run_eval.py` (new `decomposed` row + sub-questions column); `--decompose` in `run_answer_eval.py`
- **2026-12-04 23:29 (UTC+07:00)** · SUGGESTION · Open eval decision resolved as a proposal: score the fused top 5 across sub-questions (exactly what the generator sees); context stays 5 chunks so only one thing changes; decomposition and rerank not combined in this experiment
- **2026-12-05 16:03 (UTC+07:00)** · DECISION · Learner approves all 5 Day 9 changes; applied changes 1 and 2 themselves. Change 1 correct; change 2 had the new signature but the old body (`vector_docs`/`bm25_docs` → NameError), fixed by the mentor to loop over `ranked_lists` (verified identical to the old RRF on 500 random 2-list cases). Mentor applied changes 3–5 (dry-run tested with fake modules); summary column widened to fit "decomposed"
- **2026-12-05 16:03 (UTC+07:00)** · SCHEDULE · Next: learner writes `DECOMPOSE_PROMPT` (no eval-set questions as examples), then runs `run_eval.py` (sanity: must give 0.83 / 0.72), `run_eval.py --decompose`, `run_answer_eval.py --decompose`
- **2026-12-05 16:21 (UTC+07:00)** · SUGGESTION · Review of learner's `DECOMPOSE_PROMPT`: good structure and invented examples; must fix doubled braces `{{ }}` (fill() is plain text, the model would see invalid JSON examples), rule 6 mentions `eval/eval_set.csv` (model can't see it; should be "not in the question") + typo, and rules 2/3 conflict for one-entity/many-facts questions (examples show splitting; that splits q32, q34, q37, q39 and shares their 5 slots: add as a prediction)
- **2026-12-05 16:39 (UTC+07:00)** · DECISION · Learner applied the corrected prompt (option A: split only across entities). Results: sanity check OK (hybrid identical to Day 5, 0.83 / 0.72); `--decompose` 0.83 / 0.73 (rank-1 26 → 27). Goal NOT met: cross_doc still 1/3, simple 22/23 unchanged
- **2026-12-05 16:39 (UTC+07:00)** · SUGGESTION · Diagnosis from the sub_questions column: (1) q44 split into nonsense "Which was founded first, Microsoft?" (comparison copied instead of asking the underlying fact); (2) q43 never split, because no entity is named, so decomposition can't help it (needs per-company search / metadata, Day 10); (3) gpt-4o-mini ignored rule 2 and split 5 single-entity questions (q16, q34, q37, q39, q40). Proposed: add a "comparisons → underlying fact per entity" rule + a Toyota/Honda example; hold the paid answer eval until the retrieval eval shows a gain; warn about overfitting the prompt to 3 cross_doc questions
- **2026-12-05 16:45 (UTC+07:00)** · DECISION · Learner applied rule 3b + Toyota/Honda example. Retrieval with `--decompose`: 0.83 / 0.72 (rank-1 26), identical to hybrid. q44 now splits correctly ("When was Microsoft founded?" + "When was Nvidia founded?") but is still scored a miss; q16 got worse (1 → 2) from an unneeded sub-question; gpt-4o-mini still splits single-entity questions
- **2026-12-05 16:45 (UTC+07:00)** · SUGGESTION · Stop tuning the prompt (overfitting risk). Check q44 in the chat with decomposition on, to see whether the Microsoft chunk is retrieved but not the exact evidence phrase (evidence is pinned to line 144, a caption-scrambled sentence; the infobox also says "Founded April 4, 1975"). Then run the answer eval with `--decompose` once to settle Day 9
- **2026-12-05 16:50 (UTC+07:00)** · DECISION · Learner tested q44 in the chat with decomposition on: sub-questions correct; context had both company intro chunks ("Founded in 1975" / "Founded in 1993"); answer "Microsoft 1975, Nvidia 1993, so Microsoft first" is CORRECT (it was an honest refusal on Day 8). Confirms the retrieval eval under-scores q44: the fact sits in other chunks than the pinned evidence phrase (same quirk as q33)
- **2026-12-05 16:50 (UTC+07:00)** · SUGGESTION · Run `python eval/run_answer_eval.py --decompose` once; the answer eval is the fair judge for Day 9. Later (open item): let evidence accept alternatives ("any of these phrases") so the retrieval eval stops under-scoring q33/q44-type questions
- **2026-12-05 16:58 (UTC+07:00)** · DECISION · Learner ran `run_answer_eval.py --decompose`: correctness 0.90 (37/2/3) vs Day 8 baseline 0.917 (37/3/2), faithful 0.96, OOS 6/6, false refusals q40, q45. Within noise overall
- **2026-12-05 16:58 (UTC+07:00)** · SUGGESTION · Per-question diagnosis: gained q44 (refusal → correct, real); lost q45 (LinkedIn chunk squeezed out: 2 sub-questions share 5 slots); q23 became the same $12.9B → $14.4B hallucination seen with rerank (missing chunk + memory fill); q40 went from correct-by-luck to an honest partial; q42 / q47 / q16 changes are judge noise or an unneeded sub-question. Verdict: decomposition stays OFF by default (kept as `--decompose` option); cross_doc 0.67 before and after (q44 gained, q45 lost)
- **2026-12-05 16:58 (UTC+07:00)** · SUGGESTION · Optional follow-up experiment (one change): give each sub-question its own slots (e.g. top 3 per sub-question) instead of 5 shared, to test the "slots too few" explanation for q45; q23-type hallucinations go to Day 11 (firmer refusal)
- **2026-12-05 17:01 (UTC+07:00)** · SUGGESTION · Learner asked where HyDE is: it was taught but deliberately not built (schedule's build step is "add query rewriting"; one change per day; measured failures were cross-doc, not wording mismatch). Offered as an optional experiment behind a `--hyde` flag, with its specific risk (the hypothetical answer comes from the model's memory) and where it might help (messy q39/q40, paraphrase)
- **2026-12-05 17:04 (UTC+07:00)** · DECISION · Learner chooses the HyDE experiment (option 2) as the Day 9 follow-up
- **2026-12-05 17:04 (UTC+07:00)** · SUGGESTION · 4 HyDE changes proposed (awaiting approval): `HYDE` setting; learner TODO `HYDE_PROMPT` + `hyde()` + `retrieve_hyde()` (vector search with the hypothetical passage, BM25 keeps the original question, RRF top 5) + chat hookup in `RAG.py`; `--hyde` flag in `run_eval.py` (new `hyde_vector` and `hyde` rows + passage column); `--hyde` flag in `run_answer_eval.py`. Flags mutually exclusive with `--rerank` / `--decompose`
- **2026-12-05 17:04 (UTC+07:00)** · GOAL · HyDE experiment: vector hit@5 above 0.80 and at least one messy question (q39 / q40) found, with no drop in simple; answer eval only if retrieval improves
- **2026-12-05 17:04 (UTC+07:00)** · DECISION · Learner approves all 4 HyDE changes. Mentor applied them: `HYDE` setting, `hyde_llm`, TODO `HYDE_PROMPT`, `hyde()`, `retrieve_hyde()` and chat hookup in `RAG.py`; `--hyde` in both eval scripts (rows `hyde_vector` + `hyde`, column `hyde_passage`); only one of `--rerank` / `--decompose` / `--hyde` allowed. Dry-run tested with fake modules
- **2026-12-05 17:04 (UTC+07:00)** · SCHEDULE · Next: learner writes `HYDE_PROMPT` (show it before running), adds HyDE predictions to `notes/day09_rewrite.md`, runs `python eval/run_eval.py --hyde`; answer eval only if retrieval improves
- **2026-12-05 17:11 (UTC+07:00)** · SUGGESTION · Review of learner's `HYDE_PROMPT`: meets every spec item (placeholder, 2-4 sentence encyclopedia style, plain text, plausible-even-if-unsure, invented example); only a typo ("unceritain"). Approved to run `python eval/run_eval.py --hyde`
- **2026-12-05 17:16 (UTC+07:00)** · DECISION · Learner ran `run_eval.py --hyde`. hyde_vector 0.78 / 0.70 (rank-1 26) vs vector 0.80 / 0.64 (rank-1 21); hyde fused 0.80 / 0.73 vs hybrid 0.83 / 0.72. Goal NOT met (vector hit@5 not above 0.80, no messy question found); lost q45 in the fused list, q07 in the vector list
- **2026-12-05 17:16 (UTC+07:00)** · SUGGESTION · Findings: HyDE gave the biggest vector RANKING gain of the project (MRR +0.06, rank-1 21 → 26) but no coverage gain, and BM25 already supplied most of that in hybrid. q40's fake passage was factually right and still found nothing → messy questions are a source-text problem no query trick fixes. q43's passage named ExxonMobil / AT&T (memory doesn't know "these documents"); q23's passage contained the exact $12.9B → $14.4B hallucination, showing where that number comes from. Verdict: HyDE stays OFF (kept as `--hyde`), skip the paid answer eval, wrap up Day 9
- **2026-12-05 17:18 (UTC+07:00)** · DECISION · Mentor fills Day 9 results in `notes/day09_rewrite.md` (learner's predictions kept above; prediction check added); learner writes "What I learned"
- **2026-12-05 17:18 (UTC+07:00)** · SUGGESTION · Finish Day 9: write "What I learned", update PROJECT_CONTEXT.md sections (current position → Day 10, results, decisions D-34 decomposition off, D-35 HyDE off, §15 rewritten for Day 10), commit `RAG.py eval/ notes/ PROJECT_CONTEXT.md AGENTS.md`
- **2026-12-05 17:18 (UTC+07:00)** · DECISION · Day 9 closed in PROJECT_CONTEXT.md: D-34 (decomposition OFF), D-35 (HyDE OFF), results §10.4, defaults §6.2, schedule status, open problems, §15 rewritten for Day 10
- **2026-12-05 17:18 (UTC+07:00)** · SCHEDULE · Next session: Day 10 (W2D3) metadata filtering and citations; first fix RRF dropping metadata (see §15)
- **2026-12-14 02:15 (UTC+07:00)** · SUGGESTION · Learner asked whether the project used Anthropic's RAG cookbooks / Contextual Retrieval, NirDiamant's RAG_Techniques, or RAGAS context recall. Answer: none were followed explicitly; several were rebuilt by hand in spirit (fusion retrieval = hybrid+RRF, reranking, chunk-size tuning, sub-query decomposition, HyDE; faithfulness judge ≈ RAGAS faithfulness; hit@5 with evidence phrases ≈ a strict NON-LLM context recall). Not done: Contextual Retrieval / contextual chunk headers, LLM-based RAGAS context recall, semantic/proposition chunking, step-back prompting, HyPE, etc.
- **2026-12-14 02:15 (UTC+07:00)** · SUGGESTION · Two high-value additions proposed before Day 10's code: (1) LLM-based context recall (RAGAS-style claims check) to replace the over-strict evidence match (fixes q33 / q44 under-scoring); (2) Contextual Retrieval / contextual chunk headers as an experiment (chunks lack the company name; could help q43, messy, cross-doc). Awaiting learner's choice of order
- **2026-12-14 02:41 (UTC+07:00)** · DECISION · Learner adopts the 5-step Day 10 order: (1) LLM context recall metric, (2) RRF keeps metadata, (3) contextual chunk headers experiment, (4) full Contextual Retrieval if headers help, (5) citations. Start with step 1
- **2026-12-14 02:41 (UTC+07:00)** · SUGGESTION · Step 1 design (3 changes to `eval/run_eval.py`, awaiting approval): `--recall` flag; learner TODO `CONTEXT_RECALL_PROMPT` + `context_recall()` judge (gpt-4o, temp 0, JSON, score computed in code from the claims list); per-row columns + summary (mean recall, full-recall rate, by category, and a hit@5-vs-recall disagreement list to validate the judge). Design choice for the learner: strict RAGAS (every reference claim) vs question-focused (only facts the question asks for); mentor recommends question-focused, consistent with judge v2
- **2026-12-14 02:41 (UTC+07:00)** · GOAL · Step 1 done when: recall runs on the 41 rows, every hit@5-vs-recall disagreement is reviewed, and q33 / q44 are credited if their facts are in the retrieved chunks
- **2026-12-14 12:59 (UTC+07:00)** · DECISION · Learner approves the 3 step-1 changes. Mentor applied them to `eval/run_eval.py`: `--recall` flag (+ `_recall` file suffix), TODO `CONTEXT_RECALL_PROMPT`, `fill()`, `context_recall()` (gpt-4o judge, score computed in code), per-row columns `recall_list / recall / recall_claims / recall_missing / recall_reason`, summary with mean + full recall, by category, and the two DISAGREE lists. Dry-run tested with fake modules; the no-recall path is unchanged
- **2026-12-14 12:59 (UTC+07:00)** · SCHEDULE · Next: learner writes `CONTEXT_RECALL_PROMPT` (choose strict vs question-focused; show it before running), writes predictions in `notes/day10_metadata.md`, runs `python eval/run_eval.py --recall`, then reviews every DISAGREE row
- **2026-12-14 13:26 (UTC+07:00)** · DECISION · Learner chose the question-focused context recall prompt and wrote it (3 invented calibration examples: multi-chunk support with an unasked detail omitted, a comparison conclusion, and a missing fact)
- **2026-12-14 13:26 (UTC+07:00)** · SUGGESTION · Review: meets every spec item, ready to run. Only note: Example 1 treats "mapped the previously uncharted" as support for "discovered", which sets a fairly lenient paraphrase bar; watch for that in the DISAGREE review
- **2026-12-14 13:45 (UTC+07:00)** · DECISION · Learner saved the full prompt (4,634 chars) and ran `run_eval.py --recall`: hybrid hit@5 0.83 / MRR 0.72 (unchanged); LLM context recall mean 0.89, full recall 0.85. DISAGREE: q36 (phrase found, recall 0.5), q33 and q43 (phrase missing, recall 1.0)
- **2026-12-14 13:45 (UTC+07:00)** · SUGGESTION · All 3 disagreements checked against the docs, judge right every time: q33 credited from the 2023 plaque chunk ("Denny's on Berryessa Road", Nvidia.txt line 408); q43 from the Facilities chunk ("headquartered at the SpaceX Starbase near Brownsville, Texas", SpaceX.txt line 744) + Tesla HQ → q43 was NEVER a retrieval failure with hybrid, it was the strict evidence phrase; q36 over-credited by hit@5: "originally nicknamed the new search engine" is split from "BackRub" by a caption (Google.txt lines 134-137), so the retrieved chunk lacks "original name". Judge validated → use context recall as the main retrieval-quality metric from now on, keep hit@5/MRR as the free quick check. Next: step 2 (RRF keeps metadata)
- **2026-12-14 13:49 (UTC+07:00)** · DECISION · Learner's prediction (written before the run): recall LOWER than hit@5 because claims are checked strictly; disagreements from partial retrieval, chunk-boundary splits, redundant sources, incidental mentions. Check: direction wrong (0.89 > 0.83, question-focused scope credits facts found in other chunks), categories right (q36 = boundary split, q33/q43 = redundant sources)
- **2026-12-14 13:49 (UTC+07:00)** · SUGGESTION · Step 2 (2 changes, awaiting approval): (1) `reciprocal_rank_fusion()` keeps the original Document (with metadata) instead of rebuilding `Document(page_content=...)`; ranking unchanged; (2) `log_run()` stores the source for the fused list too. Verify: `run_eval.py` must still give 0.83 / 0.72, plus a one-line check that fused docs now carry `source`
- **2026-12-14 16:23 (UTC+07:00)** · DECISION · Learner approves step 2. Mentor applied both changes: RRF returns the original Documents (metadata kept); `log_run()` stores source for the fused list. Verified offline: ranking identical to the old RRF on 500 random cases (1-4 lists), every fused doc keeps `source`
- **2026-12-14 16:23 (UTC+07:00)** · SCHEDULE · Next: learner runs `python eval/run_eval.py` (must be 0.83 / 0.72) and the one-line source check; then step 3 (contextual chunk headers)
- **2026-12-14 16:29 (UTC+07:00)** · DECISION · Step 2 verified by the learner: `run_eval.py` 0.83 / 0.72 (unchanged); fused docs now carry sources. For q44 the fused top 5 = 4× Nvidia + 1× Google, 0× Microsoft (the q44 problem made visible)
- **2026-12-14 16:29 (UTC+07:00)** · SUGGESTION · Step 3: contextual chunk headers (free version of Contextual Retrieval): new setup `clean_header` (= clean + a short header naming the source document prepended to every chunk, so both the embedding and BM25 see it); learner TODO `chunk_header(source)`; build with `ingestion_pipeline.py clean_header`, compare `run_eval.py clean_header --recall` with `clean --recall` (0.83 / 0.72, recall 0.89 / full 0.85). 2 changes in `chunking.py`, awaiting approval
- **2026-12-14 17:52 (UTC+07:00)** · DECISION · Learner approves step 3. Mentor applied: `clean_header` setup in `SETUPS`; TODO `chunk_header(source)` (raises until written); `load_chunks()` prepends the header when `cfg.get("header")`. Other setups unchanged
- **2026-12-14 17:52 (UTC+07:00)** · SCHEDULE · Next: learner writes `chunk_header()`, tests it on "docs\\Tesla.txt", writes predictions, runs `ingestion_pipeline.py clean_header` then `run_eval.py clean_header --recall`
- **2026-12-14 18:52 (UTC+07:00)** · DECISION · Learner wrote `chunk_header()` and ran `clean_header --recall`: vector 0.85 / 0.68 (was 0.80 / 0.64), BM25 0.73 / 0.64 (was 0.76 / 0.63), hybrid 0.80 / 0.72 (was 0.83 / 0.72); recall mean 0.91 (was 0.89), full 0.85 (same)
- **2026-12-14 18:52 (UTC+07:00)** · SUGGESTION · Per-question: gains q23 (table now retrieved, recall 0 → 1.0), q40 (three failures found, 0.5 → 1.0); losses q32 (Google founding chunk lost, 1.0 → 0.5), q45 (LinkedIn chunk lost, 1.0 → 0.33); q44 0 → 0.5 is judge inconsistency (reason says no Microsoft info). Diagnosis: the header helps embeddings but dilutes BM25 (same company words in every chunk of a document). Verdict: mixed, inside noise; `clean` stays default. Recommendation: step 4 (LLM-written, chunk-specific context) because chunk-specific text should help BM25 instead of diluting it; cost-reduced by giving the LLM a window around the chunk instead of the whole document
- **2026-12-14 18:59 (UTC+07:00)** · DECISION · Learner chooses step 4 (Contextual Retrieval) and asks for cost tracking ("a good time to compare costs")
- **2026-12-14 18:59 (UTC+07:00)** · SUGGESTION · Two proposals awaiting approval. (A) cost tracking: new `costs.py` (price table + LangChain callback that reads token usage incl. cached tokens; embeddings counted with tiktoken at ingestion), wired into every ChatOpenAI and printed at the end of chat answers, both evals and ingestion. (B) step 4: setup `clean_context`; gpt-4o-mini writes a 1-2 sentence context per chunk from a ~3,000-char window (learner TODO `CONTEXT_PROMPT`), cached to `db/contexts_clean_context.json` so it is generated once; estimated ~$0.15 (window) vs ~$1.8 uncached / ~$1 cached (whole document). Prices from third-party pages as of Dec 2026 (gpt-4o $2.50 / $10, cached $1.25; gpt-4o-mini $0.15 / $0.60, cached $0.075; text-embedding-3-small $0.02 per 1M): learner must verify on OpenAI's pricing page
- **2026-12-14 19:09 (UTC+07:00)** · DECISION · Learner approves A (cost tracking, free to run) and B (step 4), and asks that cost output apply from this day onwards. Mentor applied: new `costs.py` (PRICES table to verify, `COSTS.handler(label)` LangChain callback, cached tokens priced separately, `report()` + `save()` → `logs/costs.jsonl`); callbacks on generator / rewriter / hyde / recall judge / answer judges; per-question cost in the chat; cost report at the end of both evals and ingestion (embedding tokens via tiktoken). Step 4: `clean_context` setup, TODO `CONTEXT_PROMPT`, `contextualize()` (gpt-4o-mini, ~3,000-char window, cache `db/contexts_clean_context.json`, saved every 25), `add_start_index` only for this setup. Offline test: cost math exact, second load made 0 LLM calls, other setups unchanged
- **2026-12-14 19:09 (UTC+07:00)** · SCHEDULE · Next: verify PRICES in `costs.py`, write `CONTEXT_PROMPT` (show before running), predictions, then `ingestion_pipeline.py clean_context` and `run_eval.py clean_context --recall`
- **2026-12-14 19:52 (UTC+07:00)** · SUGGESTION · Review of learner's `CONTEXT_PROMPT` (XML-tagged excerpt then chunk; 1-2 sentences naming company + topic; resolve pronouns from the surrounding text; no outside facts; plain text): meets every spec item, saved and compiling. Approved to run ingestion for `clean_context`
- **2026-12-14 21:26 (UTC+07:00)** · DECISION · Learner ran step 4. Ingestion `clean_context`: 658 contexts by gpt-4o-mini, $0.1215 + embeddings $0.0027 = **$0.124** (estimate was ~$0.15). Retrieval: vector 0.83 / 0.68, **BM25 0.83 / 0.68** (was 0.76 / 0.63), **hybrid 0.88 / 0.72** (was 0.83 / 0.72); **context recall 0.94, full 0.90** (was 0.89 / 0.85). Recall judge run cost $0.27 (more than building the index)
- **2026-12-14 21:26 (UTC+07:00)** · SUGGESTION · Per-question vs `clean`: gains q23 (table, 0 → 1.0, rank 2), q33 (now also found by hit@5), q36 (0.5 → 1.0, context restored the caption-split "original name"), q39 (0 → 0.5: Musk's $6.5M found); no recall losses; q45 kept (header lost it). Still < 1: q39, q40 (0.5), q41 (0.67), q44 (0). Diagnosis confirmed: chunk-specific context helps BM25 instead of diluting it. Recommendation: first technique to beat hybrid on every metric with no losses; confirm end to end with `run_answer_eval.py clean_context` (compare 0.917) before proposing it as the new default
- **2026-12-14 21:34 (UTC+07:00)** · DECISION · Learner ran `run_answer_eval.py clean_context`: correctness **0.93** (38 C / 2 P / 2 I; Day 8 `clean` 0.917), faithful **0.98** (47/48; was 46/48), out-of-scope 6/6, refused-although-answerable q44. Cost $0.52 (generator 48 calls $0.15, judges 96 calls $0.37). vs `clean`: q23 INCORRECT→CORRECT (net income table), q42 PARTIAL→CORRECT, q36 UNFAITHFUL→FAITHFUL; **q38 CORRECT→INCORRECT** (now "August 10, 2015" instead of October 24, 2015, judged FAITHFUL to its context); q39, q44, q47 unchanged
- **2026-12-14 21:34 (UTC+07:00)** · SUGGESTION · Verdict: +0.5 question net = within answer-eval noise, but the retrieval gain is real and q23 is fixed. Do not change the default yet: first find out where "August 10, 2015" came from (generated context vs source text), because a context that attaches a wrong date to a chunk is the known risk of Contextual Retrieval (context text is also fed to the generator). Needs learner's permission to read the q38 entries in `db/contexts_clean_context.json` (db/ is off-limits by rule)
- **2026-12-14 21:47 (UTC+07:00)** · DECISION · Learner allowed reading the Pichai lines in `docs/Google.txt` and the Pichai entries in `db/contexts_clean_context.json`
- **2026-12-14 21:47 (UTC+07:00)** · SUGGESTION · q38 cause found, both factors: (a) source Google.txt l.294–299 says "On August 10, 2015, Google *announced plans* to reorganize … *Upon completion* … Pichai became CEO"; the correct "October 24" is only in the garbled infobox (l.25 "appointed CEO of Google on October 24, Nasdaq: GOOG"). (b) The context for chunk `Google.txt|15232` condensed this into "reorganization into Alphabet Inc. on August 10, 2015 … with Sundar Pichai taking over as CEO", dropping "announced"/"upon completion" and packing Pichai+CEO+Google, so that chunk now outranks/overrides the infobox; the infobox context (`|602`) mentions Pichai's appointment without a date. Lesson: contexts can strip hedging and promote a chunk. Recommendation: make `clean_context` the default anyway (retrieval clearly better, answers tie, regression traced to messy source + one condensed context), log q38 as known risk, and do step 5 citations next, which makes this kind of error visible. Proposed 3 edits: chunking.py l.32, run_eval.py l.30, run_answer_eval.py l.28 default "clean" → "clean_context"
- **2026-12-14 21:49 (UTC+07:00)** · DECISION · Learner approved: default setup is now `clean_context` (chunking.py l.32 `ACTIVE_SETUP`, run_eval.py l.30, run_answer_eval.py l.28). q38 logged as known risk of contexts (condensed context dropped "announced"/"upon completion"). Next: step 5 citations
- **2026-12-14 21:49 (UTC+07:00)** · SUGGESTION · Step 5 citations, 5 proposed changes: (1) RAG.py new `source_name(doc)` helper; (2) RAG.py new `CITATION_RULES = "TODO"` constant, learner writes it; (3) RAG.py `generate_answer`: number chunks `[n] (File.txt)` instead of "- " and append CITATION_RULES, refusal sentence unchanged (affects chat AND answer eval, not retrieval eval); (4) RAG.py `ask_question`: label context printout with [n] + file, print a Sources list after the answer; (5) run_answer_eval.py: free citation check, new `citations` column + summary of uncited answers and invalid numbers. Faithfulness judge already numbers chunks `[Chunk n]` in the same order, so it can check citations. One paid run after (~$0.52); learner predicts first
- **2026-12-14 21:52 (UTC+07:00)** · DECISION · Learner approved step 5 changes 1–5. Implemented: RAG.py `source_name()`, `cited_numbers()` (also reads "[2, 4]"), `CITATION_RULES = "TODO"` with hint comments, numbered `[n] (File.txt)` documents in `generate_answer` + guard that stops if CITATION_RULES is TODO, chat prints `[n] File.txt:` and a Sources list of cited chunks; run_answer_eval.py `citations` + `bad_citations` columns and two summary lines. Compiled and dry-run with fake model/docs outside the project
- **2026-12-14 21:52 (UTC+07:00)** · GOAL · Learner writes CITATION_RULES and two predictions (score change? which question uncited/wrongly cited?); Claude reviews before the paid answer-eval run (~$0.52)
- **2026-12-14 22:03 (UTC+07:00)** · DECISION · Learner wrote CITATION_RULES (6 rules: cite every claim right after it e.g. [2]; only cite a doc that states the fact; multiple sources as [1][3]; only numbers 1-5 from the list; no citation on a refusal; no Sources section). Not yet saved in RAG.py (file still "TODO" at 22:03)
- **2026-12-14 22:03 (UTC+07:00)** · SUGGESTION · Review: prompt approved as is, no changes needed ("1-5" is accurate: RRF always returns 5 since two 5-item lists give at least 5 unique chunks). Step 4 prediction check: BM25 recovers ✓ (0.76→0.83), vector gain survives partly (0.80→0.83, header had 0.85), ingestion ~$0.10 vs actual $0.124 (closer than Claude's $0.15). Next: learner saves the prompt, writes step 5 predictions, runs answer eval
- **2026-12-14 22:14 (UTC+07:00)** · DECISION · Learner ran answer eval with citations (`clean_context`): correctness 0.94 (38 C / 3 P / 1 I), faithful 0.96 (46/48), out-of-scope 6/6, refused-although-answerable 0, uncited answers 0, invalid numbers 0. Cost $0.547 (generator input 54,930 → 63,093 tokens, +$0.02). No step-5 predictions found in notes. NOTE: this run overwrote the 21:34 CSV (same date + run name)
- **2026-12-14 22:14 (UTC+07:00)** · SUGGESTION · Findings: citation format 100% followed (42 cited answers, 6 refusals uncited, 0 invalid); q38 now cites [1][3], so the August-10 source is visible; **q44 INCORRECT→CORRECT but UNFAITHFUL**: model stopped refusing and added an uncited memory claim ("it is known that Microsoft was founded in 1975"); q40 CORRECT/UNFAITHFUL: "three previous failures" not in chunks, covered by a [5] placed at the end; q42 CORRECT→PARTIAL is judge noise (same answer). Real correctness ≈ unchanged; 0.94 is inflated by q44. Verdict: keep citations (+$0.02, fully traceable); model-memory leakage is the Day 11 refusal topic. Proposed 2 edits: timestamped result filenames in run_eval.py l.327 and run_answer_eval.py l.260 so runs never overwrite each other
- **2026-12-14 22:18 (UTC+07:00)** · DECISION · Learner approved timestamped result filenames: run_answer_eval.py l.260 and run_eval.py l.327 now use `datetime.datetime.now().strftime('%Y-%m-%d_%H%M')` (e.g. `answers_2026-12-14_2214_<run>.csv`); compiled. Learner's step 5 predictions (in notes): (3) correctness/faithfulness up, because each cited chunk has its own context; (4) q38 uncited or wrongly cited
- **2026-12-14 22:18 (UTC+07:00)** · SUGGESTION · Prediction check: (3) correctness up ✓ only on paper (0.93→0.94 via q44 memory answer), faithfulness down ✗ (0.98→0.96); mechanism off: contexts were already in the 21:34 run, citations change only the generation prompt. (4) q38 ✗/partly: its [1][3] are correct citations for a wrong claim (chunks really say Aug 10); the real citation problems were q44 (uncited memory sentence) and q40 (citation covering an unsupported claim). Next: Day 10 wrap-up (notes, PROJECT_CONTEXT/AGENTS update, commit incl. costs.py)
- **2026-12-14 22:21 (UTC+07:00)** · DECISION · Learner asked the mentor to fill the Day 10 results in `notes/day10_metadata.md` and to do the end-of-day update of PROJECT_CONTEXT.md and AGENTS.md
- **2026-12-14 22:21 (UTC+07:00)** · SUGGESTION · Done: notes results (steps 1–5, costs, prediction check, open items, empty "What I learned"); PROJECT_CONTEXT header, §6.1–6.3, §9, §10.5, D-36…D-42, §12 bugs, §13, §14, §15 Day 11 plan, §16.4–16.6 prompts (extracted from code), §17, §18; AGENTS.md current position. Commit should include `costs.py` and `logs/costs.jsonl`, never `db/`, `.env`
- **2026-12-14 22:21 (UTC+07:00)** · SCHEDULE · Day 11 (W2D4): when RAG should refuse. Focus: memory answers (q44, q40), uncited-sentence check, firmer rules, clarify vague questions (q47), judge rule for admitted outside facts; predictions in `notes/day11_refusal.md`
- **2026-12-14 22:25 (UTC+07:00)** · SUGGESTION · Learner asked for Day 10 learnings; mentor gave 10 fact-checked reference points (metrics, header vs context, generated-context risk, citations ≠ truth, memory leakage, judges disagree, cost of measuring, mechanism-based predictions, cache/overwrite engineering lessons) for the learner to rewrite in their own words in `notes/day10_metadata.md`
- **2026-12-26 20:39 (UTC+07:00)** · DECISION · Learner asked for a project README on GitHub; README.md rewritten with results, setup, eval commands and known problems (brings the W2D7 README task forward) · numbers recomputed from `eval/results/`
- **2026-12-28 11:15 (UTC+07:00)** · SUGGESTION · Learner asked if multimodal and tool calling are planned. Tool calling = Week 3 (Days 15–21); multimodal only listed as a next topic on Day 56. Proposed one small multimodal step in the Day 43 capstone spec, not now · current docs are plain text, Day 11 matters more
- **2026-12-28 11:17 (UTC+07:00)** · DECISION · Learner approved the multimodal step on Day 43 (D-43) · answers the 11:15 suggestion
- **2026-12-28 11:20 (UTC+07:00)** · DECISION · Learner starts Day 11 and wants most of Weeks 2–4 packed into one week
- **2026-12-28 11:20 (UTC+07:00)** · SUGGESTION · One-week plan for Days 11–28 (§14). Day 11: drop the uncited-sentence check (on the saved 12-14 answers it flagged 10, only q40 and q44 were unfaithful) and make one change, a learner-written `GROUNDING_RULES` in `RAG.py` · awaiting approval for the code change
- **2026-12-28 11:28 (UTC+07:00)** · DECISION · Learner approved the one-week plan (D-44) · the `RAG.py` change is not approved yet
- **2026-12-28 11:29 (UTC+07:00)** · DECISION · Learner approved the `GROUNDING_RULES` change in `RAG.py`. Added as `TODO` below `CITATION_RULES`, included in the `generate_answer` prompt, with a guard that stops while it is `TODO`; tested offline with a fake model
- **2026-12-28 11:29 (UTC+07:00)** · GOAL · Learner writes `GROUNDING_RULES` and two predictions (faithful out of 48, now 46; which correct answer may become a refusal), then reruns `eval/run_answer_eval.py` (~$0.55). Target: 48/48 faithful and 6/6 out-of-scope refused
