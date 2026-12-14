import os
import sys
from chunking import SETUPS, load_chunks, db_dir
from costs import COSTS, count_tokens
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv

load_dotenv()

def create_vector_store(chunks, persist_directory="db/chroma_db"):
    """Create and persist ChromaDB vector store"""
    print("Creating embeddings and storing in ChromaDB...")
        
    embedding_model = OpenAIEmbeddings(model="text-embedding-3-small")
    COSTS.add_embedding("ingestion embeddings", count_tokens([c.page_content for c in chunks]))
    
    # Create ChromaDB vector store
    print("--- Creating vector store ---")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=persist_directory, 
        collection_metadata={"hnsw:space": "cosine"}
    )
    print("--- Finished creating vector store ---")
    
    print(f"Vector store created and saved to {persist_directory}")
    return vectorstore

def main():
    """Main ingestion pipeline"""
    print("=== RAG Document Ingestion Pipeline ===\n")
    
    # Which chunking setup to build (see chunking.py). Usage: python ingestion_pipeline.py recursive
    setup = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    if setup not in SETUPS:
        raise SystemExit(f"Unknown setup '{setup}'. Choose from: {', '.join(SETUPS)}")
    persistent_directory = db_dir(setup)
    print(f"Setup: {setup} {SETUPS[setup]}  ->  {persistent_directory}\n")
    
    # Check if vector store already exists
    if os.path.exists(persistent_directory):
        print("✅ Vector store already exists. No need to re-process documents.")
        
        embedding_model = OpenAIEmbeddings(model="text-embedding-3-small")
        vectorstore = Chroma(
            persist_directory=persistent_directory,
            embedding_function=embedding_model, 
            collection_metadata={"hnsw:space": "cosine"}
        )
        print(f"Loaded existing vector store with {vectorstore._collection.count()} documents")
        return vectorstore
    
    print("Persistent directory does not exist. Initializing vector store...\n")
    
    # Steps 1 + 2: load and split, using the setup's settings from chunking.py
    chunks = load_chunks(setup)
    print(f"{len(chunks)} chunks")

    for chunk in chunks[:3]:
        print(f"\n--- {chunk.metadata['source']} ({len(chunk.page_content)} chars) ---")
        print(chunk.page_content)
    
    # # Step 3: Create vector store
    vectorstore = create_vector_store(chunks, persistent_directory)
    
    print("\n✅ Ingestion complete! Your documents are now ready for RAG queries.")
    COSTS.report(f"ingestion {setup}")
    COSTS.save(f"ingestion {setup}")
    return vectorstore

if __name__ == "__main__":
    main()





