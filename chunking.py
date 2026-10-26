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
    # Size experiments that ran WITHOUT cleaning (the regex bug), relabelled honestly:
    "recursive_400":  {"splitter": "recursive", "size": 400,  "overlap": 80,  "clean": False},
    "recursive_1200": {"splitter": "recursive", "size": 1200, "overlap": 200, "clean": False},
    # Experiment 3: your choice, e.g.
    "clean_400":  {"splitter": "recursive", "size": 400,  "overlap": 80,  "clean": True},
    "clean_1200": {"splitter": "recursive", "size": 1200, "overlap": 200, "clean": True},
}

# RAG.py and the eval pick the setup from this environment variable.
ACTIVE_SETUP = os.getenv("RAG_SETUP", "clean")   # Day 4 winner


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
        splitter = RecursiveCharacterTextSplitter(chunk_size=cfg["size"], chunk_overlap=cfg["overlap"])

    return splitter.split_documents(documents)
