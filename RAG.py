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

def log_run(query, vector_docs, bm25_docs, hybrid_docs, answer):
    os.makedirs("logs", exist_ok=True)
    record = {
        "time": datetime.datetime.now().isoformat(timespec="seconds"),
        "query": query,
        "vector": [{"source": d.metadata.get("source"), "text": d.page_content} for d in vector_docs],
        "bm25": [{"source": d.metadata.get("source"), "text": d.page_content} for d in bm25_docs],
        "hybrid":[d.page_content for d in hybrid_docs],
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

def reciprocal_rank_fusion(vector_docs, bm25_docs, k=5):
    # Reciprocal Rank Fusion (RRF) algorithm
    rrf_score = {}
    
    # Process vector search results
    for rank, doc in enumerate(vector_docs):
        doc_content = doc.page_content
        rrf_score[doc_content] = rrf_score.get(doc_content, 0) + 1 / (rank + 60)
        
    # Process BM25 keyword search results
    for rank, doc in enumerate(bm25_docs):
        doc_content = doc.page_content
        rrf_score[doc_content] = rrf_score.get(doc_content, 0) + 1 / (rank + 60)
    
    # Sort docs by their combined RRF score
    sorted_docs = sorted(rrf_score.items(), key=lambda x: x[1], reverse=True)
    
    # Reconstruct document objects (just taking the top k)
    hybrid_docs = [Document(page_content=content) for content, score in sorted_docs[:k]]
    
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

model = ChatOpenAI(model="gpt-4o", temperature=0)
chat_history = []


def generate_answer(question, docs):
    """Build the prompt from the retrieved chunks and ask GPT-4o.

    Used by the chat (ask_question) AND by eval/run_answer_eval.py,
    so the eval always tests the exact prompt the chat uses.
    """
    combined_input = f"""Based on the following documents, please answer this question: {question}

    Documents:
    {chr(10).join([f"- {doc.page_content}" for doc in docs])}

    Please provide a clear, helpful answer using only the information from these documents. If you can't find the answer in the documents, say "I don't have enough information to answer that question based on the provided documents."
    """

    messages = [
        SystemMessage(content="You are a helpful assistant."),
        HumanMessage(content=combined_input),
    ]

    result = model.invoke(messages)
    return result.content


def ask_question(user_query):
    print(f"\nSearching for: {user_query}")
    
    vector_docs = chroma_retriever.invoke(user_query)
    bm25_docs = bm25_retriever.invoke(user_query)

    hybrid_docs = reciprocal_rank_fusion(vector_docs, bm25_docs, k=5)

    print("\n--- Hybrid Context Used ---")
    for i, doc in enumerate(hybrid_docs, 1):
        print(f"Doc {i}: {doc.page_content[:100]}...")

    answer = generate_answer(user_query, hybrid_docs)

    print(f"\n--- Answer ---\n")
    print(answer)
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