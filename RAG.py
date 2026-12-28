from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_community.retrievers import BM25Retriever
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_core.documents import Document
import os, re, json, datetime
from chunking import ACTIVE_SETUP, load_chunks, db_dir
from costs import COSTS

def log_run(query, vector_docs, bm25_docs, hybrid_docs, answer):
    os.makedirs("logs", exist_ok=True)
    record = {
        "time": datetime.datetime.now().isoformat(timespec="seconds"),
        "query": query,
        "vector": [{"source": d.metadata.get("source"), "text": d.page_content} for d in vector_docs],
        "bm25": [{"source": d.metadata.get("source"), "text": d.page_content} for d in bm25_docs],
        "hybrid": [{"source": d.metadata.get("source"), "text": d.page_content} for d in hybrid_docs],
        "answer": answer,
    }
    with open("logs/runs.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


load_dotenv()

# ---- Retrieval settings (Day 5). The eval sets these through environment variables. ----
BM25_TOKENIZER = os.getenv("RAG_BM25_TOKENIZER", "simple")  # "default" = LangChain's text.split(), "simple" = bm25_tokenize()
THRESHOLD = os.getenv("RAG_THRESHOLD", "0.5")                # a similarity cut-off, or "none" to switch it off
POOL = int(os.getenv("RAG_POOL", "5"))                       # how many candidates EACH retriever passes to RRF
RERANK = os.getenv("RAG_RERANK", "off")               # "on" = rerank fused candidates with a cross-encoder
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
DECOMPOSE = os.getenv("RAG_DECOMPOSE", "off")           # "on" = split multi-part questions into sub-questions before retrieval
REWRITE_MODEL = "gpt-4o-mini"
HYDE = os.getenv("RAG_HYDE", "off")   # "on" = vector search with a hypothetical answer passage (HyDE)

persistent_directory = db_dir(ACTIVE_SETUP)
if not os.path.exists(persistent_directory):
    raise SystemExit(f"No vector DB at {persistent_directory}. Run: python ingestion_pipeline.py {ACTIVE_SETUP}")

# Chunks come from chunking.py, the same function ingestion uses,
# so BM25 and the vector DB always see identical chunks.
chunks = load_chunks(ACTIVE_SETUP)
print(f"[RAG] setup={ACTIVE_SETUP}  chunks={len(chunks)}  db={persistent_directory}")

# Load embeddings and vector store
embedding_model = OpenAIEmbeddings(model="text-embedding-3-small")

db = Chroma(
    persist_directory=persistent_directory,
    embedding_function=embedding_model,
    collection_metadata={"hnsw:space": "cosine"}  
)

# Search for relevant documents
# query = "How much did Microsoft pay to acquire GitHub?"

if THRESHOLD.lower() == "none":
    chroma_retriever = db.as_retriever(search_type="similarity", search_kwargs={"k": POOL})
else:
    chroma_retriever = db.as_retriever(
        search_type="similarity_score_threshold",
        search_kwargs={"k": POOL, "score_threshold": float(THRESHOLD)},  # drop chunks below this similarity
    )


def bm25_tokenize(text):
    r"""TODO (Day 5, about 2 lines).

    Turn text into the list of words BM25 counts. The default is text.split(), which
    keeps capitals and punctuation attached, so the query word "Nvidia?" never
    matches "Nvidia" in the documents.

    Make it:
      - lowercase the text
      - return only the runs of letters/digits, dropping punctuation

    bm25_tokenize("Who founded Nvidia?")  -> ["who", "founded", "nvidia"]
    bm25_tokenize("US$7.5 billion")       -> ["us", "7", "5", "billion"]
    Hint: re.findall(r"\w+", ...)
    """
    text = text.lower()
    tokens = re.findall(r"\w+", text)

    return tokens
    # raise NotImplementedError("Write bm25_tokenize() in RAG.py")


if BM25_TOKENIZER == "simple":
    # The SAME function tokenizes the chunks and every query, so they always match.
    bm25_retriever = BM25Retriever.from_documents(chunks, k=POOL, preprocess_func=bm25_tokenize)
else:
    bm25_retriever = BM25Retriever.from_documents(chunks, k=POOL)
print(f"[RAG] bm25 tokenizer={BM25_TOKENIZER}  threshold={THRESHOLD}  pool={POOL}")

def reciprocal_rank_fusion(*ranked_lists, k=5):
    # Reciprocal Rank Fusion (RRF) algorithm
    rrf_score = {}
    original = {}   # chunk text -> the first Document seen with that text (keeps its metadata)
    
    # Every list gets an equal vote: vector + BM25 for one question,
    # or vector + BM25 for EACH sub-question when decomposition is on.
    for ranked_list in ranked_lists:
        for rank, doc in enumerate(ranked_list):
            doc_content = doc.page_content
            rrf_score[doc_content] = rrf_score.get(doc_content, 0) + 1 / (rank + 60)
            original.setdefault(doc_content, doc)
    
    # Sort docs by their combined RRF score
    sorted_docs = sorted(rrf_score.items(), key=lambda x: x[1], reverse=True)
    
    # Return the ORIGINAL documents (with metadata such as the source file), top k only
    hybrid_docs = [original[content] for content, score in sorted_docs[:k]]
    
    return hybrid_docs

reranker = None
if RERANK == "on":
    from sentence_transformers import CrossEncoder
    reranker = CrossEncoder(RERANK_MODEL)

def rerank(question, docs, top_n=5):
    r"""TODO (Day 6, about 4 lines).

    Score every (question, chunk) pair with the cross-encoder, then return the
    top_n docs, highest score first.

      pairs = [(question, d.page_content) for d in docs]   # one pair per chunk
      scores = reranker.predict(pairs)                      # one number per pair
      then sort docs by their score (highest first) and return the first top_n
    Hint: sorted(zip(docs, scores), key=lambda pair: pair[1], reverse=True)
    """
    pairs = [(question, d.page_content) for d in docs]
    scores = reranker.predict(pairs)
    sorted_pairs = sorted(zip(docs, scores), key=lambda pair: pair[1], reverse=True)
    return [doc for doc, score in sorted_pairs][:top_n]

rewriter = ChatOpenAI(model=REWRITE_MODEL, temperature=0, callbacks=[COSTS.handler("rewriter")]).bind(response_format={"type": "json_object"})

# TODO (Day 9): write the decomposition prompt.
# It must:
#   - contain {question} and the word JSON, and ask for exactly {"queries": ["...", "..."]}
#   - return the question UNCHANGED as a single query when it asks about one thing
#   - split into one standalone query per entity/fact when it compares or asks about several,
#     each query naming its entity explicitly (never "it" / "they")
#   - at most 3 queries; never answer the question; never add facts
#   - if you add examples, invent them: do NOT use questions from eval/eval_set.csv
DECOMPOSE_PROMPT = """You are a search query decomposition assistant for a retrieval-augmented generation (RAG) pipeline. Your task is to turn a user question into standalone search queries.

Follow these rules strictly:
1. Return ONLY valid JSON in the exact format: {"queries": ["...", "..."]}
2. If the question is about a single entity, return the question UNCHANGED as a single-item list, even if it asks several things about that entity.
3. If the question compares or asks about multiple entities, split it into one standalone query per entity.
3b. When the question compares entities (which is bigger, older, first, ...), each query must ask for the underlying fact about ONE entity (e.g. "When was X founded?"), never repeat the comparison.
4. Every query must explicitly name its target entity. Never use pronouns like "it", "they", "them", or "their".
5. Generate at most 3 queries.
6. Never answer the question, and never add facts or assumptions that are not in the question.

Examples:
Question: What is the boiling point of water?
JSON: {"queries": ["What is the boiling point of water?"]}

Question: When was the Eiffel Tower built, and who designed it?
JSON: {"queries": ["When was the Eiffel Tower built, and who designed it?"]}

Question: How does the battery life of the Pixel 8 compare to the iPhone 15, and what are their charging speeds?
JSON: {"queries": ["What is the battery life and charging speed of the Pixel 8?", "What is the battery life and charging speed of the iPhone 15?"]}

Question: Which is older, Toyota or Honda?
JSON: {"queries": ["When was Toyota founded?", "When was Honda founded?"]}

Question: {question}
JSON:
"""


def decompose(question):
    """Ask the rewriter for 1-3 standalone search queries. Falls back to [question] if the reply is unusable."""
    if DECOMPOSE_PROMPT.strip() == "TODO":
        raise NotImplementedError("Write DECOMPOSE_PROMPT in RAG.py")
    reply = rewriter.invoke([HumanMessage(content=DECOMPOSE_PROMPT.replace("{question}", question))]).content
    try:
        queries = [q.strip() for q in json.loads(reply).get("queries", []) if isinstance(q, str) and q.strip()]
    except json.JSONDecodeError:
        print(f"[decompose] unreadable reply, using the original question: {reply[:100]}")
        queries = []
    return queries[:3] or [question]


def retrieve_decomposed(question, k=5):
    """Search every sub-question with vector + BM25, fuse ALL the lists with RRF, return (sub_questions, top-k docs)."""
    sub_questions = decompose(question)
    lists = []
    for sq in sub_questions:
        lists.append(chroma_retriever.invoke(sq))
        lists.append(bm25_retriever.invoke(sq))
    return sub_questions, reciprocal_rank_fusion(*lists, k=k)


hyde_llm = ChatOpenAI(model=REWRITE_MODEL, temperature=0, callbacks=[COSTS.handler("hyde")])   # plain text reply, no JSON

# TODO (Day 9, HyDE): write the hypothetical-document prompt.
# It must:
#   - contain {question}
#   - ask for a SHORT passage (2-4 sentences) written like an encyclopedia article that answers the question
#   - plain text only: no preamble ("Sure, here's..."), no bullet points, no JSON
#   - tell the model to write a plausible passage even if it isn't sure of the facts
#     (wording matters more than accuracy here; the real answer still comes from the retrieved chunks)
#   - if you add examples, invent them: do NOT use questions from eval/eval_set.csv
HYDE_PROMPT = """Write a short passage (2-4 sentences) in the style of an encyclopedia article that directly answers the question below.

RULES:
1. Output plain text only. Do not include any preamble (such as "Sure, here's..."), conversational filler, bullet points, markdown formatting, or JSON.
2. Write a plausible, authoritative-sounding passage even if you are uncertain of the exact facts; matching the vocabulary and phrasing of a reference document is more important than factual accuracy.

EXAMPLE:
Question: What causes the green color in the aurora borealis?
Passage: The green hue of the aurora borealis is primarily caused by solar wind particles colliding with oxygen molecules in Earth's upper atmosphere at altitudes of approximately 100 to 300 kilometers. When these excited oxygen atoms return to their ground state, they emit photons at a wavelength of 557.7 nanometers, which appears bright green to the human eye.

Question: {question}
Passage:

"""


def hyde(question):
    """Ask the LLM for a short hypothetical passage that answers the question."""
    if HYDE_PROMPT.strip() == "TODO":
        raise NotImplementedError("Write HYDE_PROMPT in RAG.py")
    return hyde_llm.invoke([HumanMessage(content=HYDE_PROMPT.replace("{question}", question))]).content.strip()


def retrieve_hyde(question, k=5):
    """Vector search with the hypothetical passage, BM25 with the original question, fused with RRF.
    Returns (passage, hyde_vector_docs, top-k docs)."""
    passage = hyde(question)
    hyde_vector_docs = chroma_retriever.invoke(passage)
    bm25_docs = bm25_retriever.invoke(question)
    return passage, hyde_vector_docs, reciprocal_rank_fusion(hyde_vector_docs, bm25_docs, k=k)


model = ChatOpenAI(model="gpt-4o", temperature=0, callbacks=[COSTS.handler("generator")])
chat_history = []


# ---------------- Day 10, step 5: citations ----------------
def source_name(doc):
    r"""docs\Google.txt -> Google.txt (works with / and \ paths)."""
    return doc.metadata.get("source", "unknown").replace("\\", "/").split("/")[-1]


def cited_numbers(text):
    """Document numbers cited in an answer, in order, no repeats: "x [1][3]. y [1, 2]" -> [1, 3, 2]."""
    found = []
    for group in re.findall(r"\[(\d+(?:\s*,\s*\d+)*)\]", text):
        for n in re.findall(r"\d+", group):
            if int(n) not in found:
                found.append(int(n))
    return found


# TODO (you): tell GPT-4o how to cite. Cover:
#   - cite with the document number in brackets, e.g. [2], right after the sentence/claim it supports
#   - only cite a document that actually contains that fact
#   - a fact combining two documents gets both numbers, e.g. [1][3]
#   - only use the numbers shown in the Documents list (1-5)
#   - the refusal sentence needs no citation
#   - no "Sources" list at the end (the code prints one)
CITATION_RULES = """CITATION RULES:
- Cite every factual claim using the supporting document's number in brackets immediately after the sentence or claim it supports, e.g. [2].
- Only cite a document if it actually states the fact you are claiming.
- When a single sentence or claim combines facts from multiple documents, place all supporting document numbers in separate brackets, e.g. [1][3].
- Only use document numbers shown in the provided Documents list (1-5); never invent or extrapolate numbers.
- Do not attach a citation to a refusal sentence when the documents do not contain the answer.
- Do not include a "Sources" or bibliography section at the end of your response."""

# TODO (you, Day 11): stop GPT-4o from answering out of its own memory. Cover:
#   - never add a fact that isn't in the documents, even a well-known one
#   - if only part of the answer is there, give that part and say what is missing
#     (don't use the full "I don't have enough information" sentence for this: the eval counts it as a refusal)
#   - don't draw a conclusion when one of the facts it needs is missing
#   - if you add examples, invent them: do NOT use questions from eval/eval_set.csv
GROUNDING_RULES = """TODO"""


def generate_answer(question, docs):
    """Build the prompt from the retrieved chunks and ask GPT-4o.

    Used by the chat (ask_question) AND by eval/run_answer_eval.py,
    so the eval always tests the exact prompt the chat uses.
    """
    if CITATION_RULES.strip() == "TODO":
        raise SystemExit("Write CITATION_RULES in RAG.py first.")
    if GROUNDING_RULES.strip() == "TODO":
        raise SystemExit("Write GROUNDING_RULES in RAG.py first.")

    documents = "\n\n".join(f"[{n}] ({source_name(doc)})\n{doc.page_content}" for n, doc in enumerate(docs, 1))
    combined_input = f"""Based on the following documents, please answer this question: {question}

    Documents:
    {documents}

    Please provide a clear, helpful answer using only the information from these documents. If you can't find the answer in the documents, say "I don't have enough information to answer that question based on the provided documents."

    {CITATION_RULES}

    {GROUNDING_RULES}
    """

    messages = [
        SystemMessage(content="You are a helpful assistant."),
        HumanMessage(content=combined_input),
    ]

    result = model.invoke(messages)
    return result.content


def ask_question(user_query):
    cost_before = COSTS.total()
    print(f"\nSearching for: {user_query}")
    
    vector_docs = chroma_retriever.invoke(user_query)
    bm25_docs = bm25_retriever.invoke(user_query)

    if DECOMPOSE == "on":
        sub_questions, hybrid_docs = retrieve_decomposed(user_query, k=5)
        print(f"Sub-questions: {sub_questions}")
    elif HYDE == "on":
        passage, _, hybrid_docs = retrieve_hyde(user_query, k=5)
        print(f"HyDE passage: {passage}")
    else:
        hybrid_docs = reciprocal_rank_fusion(vector_docs, bm25_docs, k=5)

    print("\n--- Hybrid Context Used ---")
    for i, doc in enumerate(hybrid_docs, 1):
        print(f"[{i}] {source_name(doc)}: {doc.page_content[:100]}...")

    answer = generate_answer(user_query, hybrid_docs)

    print(f"\n--- Answer ---\n")
    print(answer)
    print("\n--- Sources ---")
    cited = cited_numbers(answer)
    for n in cited:
        if 1 <= n <= len(hybrid_docs):
            print(f"[{n}] {source_name(hybrid_docs[n - 1])}: {hybrid_docs[n - 1].page_content[:100]}...")
        else:
            print(f"[{n}] (invalid: there are only {len(hybrid_docs)} documents)")
    if not cited:
        print("(no citations in this answer)")
    print(f"\n[cost] this question: ${COSTS.total() - cost_before:.5f}   session total: ${COSTS.total():.4f}")
    log_run(user_query, vector_docs, bm25_docs, hybrid_docs, answer)


def start_chat():
    print("========================================")
    print("🤖 Interactive Hybrid Search RAG Ready!")
    print("Type 'quit' to exit.")
    print("========================================")

    while True:
        query = input("\nYour Question: ")
        if query.lower() == "quit":
            print("Goodbye!")
            break

        if not query.strip():
            continue
        ask_question(query)

if __name__ == "__main__":
    start_chat()