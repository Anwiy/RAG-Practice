# RAG-Practice

This is my process of learning to become an AI Engineer, starting with RAG.

It is a question-answering system over five Wikipedia articles (Google, Microsoft, Nvidia, SpaceX and Tesla). It finds relevant passages with vector and keyword search, then GPT-4o answers from those passages and cites them. The project started as tutorial code. Since then, each retrieval change has been tested on its own against a fixed set of 48 questions, and only the changes that helped are switched on.

## Results

| Retrieval (41 questions) | First version | Now |
|---|---|---|
| Right passage in the top 5 (hit@5) | 0.78 | **0.88** |
| How high it ranks (MRR) | 0.60 | **0.72** |

| Answers (48 questions) | Now |
|---|---|
| Correctness, on the 42 answerable questions | **0.94** |
| Answers fully supported by the retrieved passages | **46 of 48** |
| Out-of-scope questions correctly refused | **6 of 6** |

Answers are graded by GPT-4o acting as a judge. The set is small: one retrieval question is worth about 0.024, so I treat differences under 0.05 as noise.

### What I tried

| Change | hit@5 | MRR | Kept? |
|---|---|---|---|
| Baseline: 800-character chunks, raw text | 0.78 | 0.60 | |
| Overlapping chunks, with the Notes and References sections removed | 0.80 | 0.66 | Yes |
| Keyword search that ignores case and punctuation | 0.83 | 0.72 | Yes |
| Reranking 20 candidates per search with a cross-encoder | 0.85 | 0.74 | No: one more question found, for about 2 extra seconds each |
| Splitting questions into sub-questions | 0.83 | 0.72 | No: fixed one answer and broke another |
| Searching with a made-up answer (HyDE) | 0.80 | 0.73 | No: found fewer passages |
| Company name added to every chunk | 0.80 | 0.72 | No: helped vector search but hurt keyword search |
| A short AI-written context added to every chunk | **0.88** | 0.72 | **Yes** |

From reranking down, each change was added to the 0.83 / 0.72 version, not to the row above it. The reasoning and per-question results are in [`notes/`](notes/), and the raw scores are in [`eval/results/`](eval/results/).

## How it works

```mermaid
flowchart TD
    A["docs/*.txt"] --> B[Remove references, split into 658 chunks]
    B --> C[GPT-4o mini adds a short context to each chunk]
    C --> D[(Chroma vector search)]
    C --> E[(BM25 keyword search)]
    Q[Question] --> D
    Q --> E
    D --> F["Reciprocal Rank Fusion: best 5 chunks"]
    E --> F
    F --> G[GPT-4o answers with citations]
```

This technique of adding context to chunks is Anthropic's [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval).

## Run it

You need Python 3.11 and an OpenAI API key. Run everything from the project folder.

**1. Get the code and create a virtual environment**

```bash
git clone https://github.com/Anwiy/RAG-Practice.git
cd RAG-Practice
python -m venv venv
```

Activate it with `venv\Scripts\activate` on Windows, or `source venv/bin/activate` on macOS and Linux.

**2. Install the packages**

```bash
python -m pip install langchain==0.3.27 langchain-openai==0.3.32 langchain-community==0.3.29 langchain-chroma==0.2.5 langchain-text-splitters==0.3.9 chromadb==1.0.20 rank-bm25==0.2.2 openai==1.101.0 tiktoken==0.11.0 python-dotenv==1.1.1
```

These are the packages the code uses, at the versions in `requirements.txt`. The full file also lists `uvloop`, which does not support Windows.

**3. Add your key** in a file named `.env` (already ignored by git)

```
OPENAI_API_KEY=your-key-here
```

**4. Build the database, then start the chat**

```bash
python ingestion_pipeline.py clean_context
python RAG.py
```

Building cost about $0.12 when I ran it, and only happens once. Always include `clean_context`, because without it the script builds the old baseline. The chat prints the answer, its sources and the cost of each question. Type `quit` to exit.

## Run the evaluations

| Command | What it measures | Cost when I ran it |
|---|---|---|
| `python eval/run_eval.py` | hit@5 and MRR | Almost free |
| `python eval/run_eval.py --recall` | Also checks that every needed fact was retrieved | About $0.27 |
| `python eval/run_answer_eval.py` | Correctness, faithfulness and citations | About $0.55 |

The experiments I switched off were run on the older `clean` setup. To repeat them, build it with `python ingestion_pipeline.py clean`, then run `python eval/run_eval.py clean` with `--decompose`, `--hyde` or `--pool 20 --rerank`. Reranking also needs `python -m pip install sentence-transformers`.

## Project layout

| Path | What it is |
|---|---|
| `RAG.py` | Search, answer generation and the chat |
| `chunking.py` | Text cleaning, chunking setups and chunk contexts |
| `ingestion_pipeline.py` | Builds the vector database |
| `costs.py` | Tracks tokens and cost |
| `docs/` | The five source articles |
| `eval/` | The 48 questions, evaluation scripts and results |
| `notes/` | Predictions, results and lessons from each day |
| `reference/` | Earlier tutorial scripts, kept for reference |
| `PROJECT_CONTEXT.md` | Full decision log and study schedule |

## Known problems

- GPT-4o sometimes adds facts from its own memory. In the latest run this happened in 2 of 48 answers. Fixing it is the next step.
- An AI-written context can distort its source. One of them led to a wrong date for when Sundar Pichai became Google's CEO.
- Some source text was scrambled when the articles were converted from PDF, so a few facts are hard to find.
- The chat has no memory, so follow-up questions like "who founded it?" don't work yet.

## Source text

The articles in `docs/` come from Wikipedia and are available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
