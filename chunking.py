"""One place that decides how the documents are chunked.

Both ingestion_pipeline.py (builds the vector DB) and RAG.py (builds BM25)
call load_chunks(), so the two retrievers always see identical chunks.

To try a new chunking setup: add an entry to SETUPS, then
    python ingestion_pipeline.py <setup>     # builds db/chroma_<setup>
    python eval/run_eval.py <setup>          # scores it
"""
import os
import re

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import CharacterTextSplitter, RecursiveCharacterTextSplitter

SETUPS = {
    # Change ONE thing per experiment so you know what caused the difference.
    "baseline":  {"splitter": "character", "size": 800, "overlap": 0,   "clean": False},  # Day 3 numbers
    "recursive": {"splitter": "recursive", "size": 800, "overlap": 150, "clean": False},  # Experiment 1
    "clean":     {"splitter": "recursive", "size": 800, "overlap": 150, "clean": True},   # Experiment 2
    "clean_header": {"splitter": "recursive", "size": 800, "overlap": 150, "clean": True, "header": True},   # Day 10
    "clean_context": {"splitter": "recursive", "size": 800, "overlap": 150, "clean": True, "context": True},  # Day 10, step 4
    # Size experiments that ran WITHOUT cleaning (the regex bug), relabelled honestly:
    "recursive_400":  {"splitter": "recursive", "size": 400,  "overlap": 80,  "clean": False},
    "recursive_1200": {"splitter": "recursive", "size": 1200, "overlap": 200, "clean": False},
    # Experiment 3: your choice, e.g.
    "clean_400":  {"splitter": "recursive", "size": 400,  "overlap": 80,  "clean": True},
    "clean_1200": {"splitter": "recursive", "size": 1200, "overlap": 200, "clean": True},
}

# RAG.py and the eval pick the setup from this environment variable.
ACTIVE_SETUP = os.getenv("RAG_SETUP", "clean_context")   # Day 10 winner


def db_dir(setup):
    """Each setup gets its own vector DB folder, so experiments never mix."""
    return "db/chroma_db" if setup == "baseline" else f"db/chroma_{setup}"


def clean_text(text):
    r"""DONE (about 3 lines).

    Remove the Notes / References section, which is about two-thirds of each
    file and is made of citations like '73. Arrington, Michael (October 9, 2006)...'.

    In every file that section starts at a line that is exactly 'Notes' or
    'References'. Find the first such line and return only the text before it.
    If there is no such line, return the text unchanged.

    Hint:
        match = re.search(r"^\s*(Notes|References)\s*$", text, re.MULTILINE)   # ONE backslash before s
        match.start() is where that line begins.
    """
    match = re.search(r"^\s*(Notes|References)\s*$", text, re.MULTILINE)
    if match is None:
        return text

    return text[:match.start()].rstrip()


def chunk_header(source):
    r"""TODO (Day 10, about 2-3 lines).

    source is a path like "docs\\Tesla.txt" (Windows) or "docs/Tesla.txt".
    Return a short header naming the document, ending with a blank line, e.g.
        chunk_header("docs\\Tesla.txt") -> "Document: Tesla (Wikipedia article)\n\n"
    Hint: os.path.basename() then os.path.splitext(). (On Windows both / and \\ work as separators.)
    """
    filename = os.path.basename(source)
    header = os.path.splitext(filename)[0]
    return f"Document: {header} (Wikipedia article)\n\n"


# ---------------------------------------------------------------------------------------------
# Contextual Retrieval (Day 10, step 4): an LLM writes a short context for each chunk,
# from a window of text around it, and the context is prepended before embedding / BM25.
# ---------------------------------------------------------------------------------------------
CONTEXT_MODEL = "gpt-4o-mini"
CONTEXT_WINDOW = 3000  # characters of the document around each chunk that the LLM sees

# TODO (Day 10, step 4): write the context prompt.
# It must:
#   - use the placeholders {doc_name}, {window} and {chunk}, with the WINDOW BEFORE THE CHUNK
#   - ask for 1-2 sentences (about 50-100 tokens) that situate the chunk in its document
#     for search: name the company and the topic of the chunk
#   - plain text only (no preamble, no bullets, no JSON); no facts that are not in the window
CONTEXT_PROMPT = """<document name="{doc_name}">
{window}
</document>

Here is the chunk we want to situate within the document:
<chunk>
{chunk}
</chunk>

Write 1-2 sentences (about 50-100 tokens) to situate this chunk within the document for search retrieval. Explicitly name the company ({doc_name}) and the specific topic of the chunk, resolving any ambiguous pronouns or references using the surrounding text. Rely strictly on facts stated in the document excerpt above—do not add any outside knowledge or assumptions. Output plain text only: no preamble, no labels, no bullet points, and no JSON."""


def contextualize(chunks, documents, setup):
    """Prepend an LLM-written context to every chunk. Contexts are cached in db/contexts_<setup>.json,
    so you pay once (during ingestion); later runs read the file instead of calling the API."""
    if CONTEXT_PROMPT.strip() == "TODO":
        raise NotImplementedError("Write CONTEXT_PROMPT in chunking.py")
    import json
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import HumanMessage
    from costs import COSTS

    cache_path = f"db/contexts_{setup}.json"
    cache = {}
    if os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as f:
            cache = json.load(f)
    doc_text = {doc.metadata["source"]: doc.page_content for doc in documents}
    llm = ChatOpenAI(model=CONTEXT_MODEL, temperature=0, callbacks=[COSTS.handler("context writer")])

    def save():
        os.makedirs("db", exist_ok=True)
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False, indent=0)

    new = 0
    for chunk in chunks:
        source, start = chunk.metadata["source"], chunk.metadata["start_index"]
        key = f"{source}|{start}"
        if key not in cache:
            text = doc_text[source]
            middle = start + len(chunk.page_content) // 2
            begin = max(0, middle - CONTEXT_WINDOW // 2)
            window = text[begin:begin + CONTEXT_WINDOW]
            doc_name = os.path.splitext(os.path.basename(source))[0]
            prompt = CONTEXT_PROMPT.replace("{doc_name}", doc_name).replace("{window}", window).replace("{chunk}", chunk.page_content)
            cache[key] = llm.invoke([HumanMessage(content=prompt)]).content.strip()
            new += 1
            if new % 25 == 0:
                save()  # don't lose paid work if the run is interrupted
                print(f"  contexts written: {new}")
        chunk.page_content = cache[key] + "\n\n" + chunk.page_content
    if new:
        save()
    print(f"[contexts] {new} newly written, {len(chunks) - new} read from {cache_path}")
    return chunks


def load_chunks(setup):
    if setup not in SETUPS:
        raise SystemExit(f"Unknown setup '{setup}'. Choose from: {', '.join(SETUPS)}")
    cfg = SETUPS[setup]

    loader = DirectoryLoader("docs", glob="*.txt", loader_cls=TextLoader,
                             loader_kwargs={"encoding": "utf-8"})
    documents = loader.load()

    if cfg["clean"]:
        for doc in documents:
            doc.page_content = clean_text(doc.page_content)

    if cfg["splitter"] == "character":
        splitter = CharacterTextSplitter(chunk_size=cfg["size"], chunk_overlap=cfg["overlap"])
    else:
        # add_start_index records where each chunk starts (needed for the context window, step 4 only)
        splitter = RecursiveCharacterTextSplitter(chunk_size=cfg["size"], chunk_overlap=cfg["overlap"],
                                                  add_start_index=bool(cfg.get("context")))

    chunks = splitter.split_documents(documents)
    if cfg.get("header"):
        # Contextual chunk header (Day 10): every chunk says which document it comes from,
        # so the embedding, BM25, the generator and the recall judge all see it.
        for chunk in chunks:
            chunk.page_content = chunk_header(chunk.metadata["source"]) + chunk.page_content
    if cfg.get("context"):
        chunks = contextualize(chunks, documents, setup)
    return chunks
