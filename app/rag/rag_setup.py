# rag_setup.py
# Run this script once to build the vector store.

import requests
import chromadb


# -----------------------------
# Configuration
# -----------------------------

OLLAMA_URL = "http://localhost:11434/api/embeddings"
EMBED_MODEL = "nomic-embed-text"

CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "company_docs"


# -----------------------------
# Documents
# -----------------------------

# For this simple test, the document is manually
# split into chunks instead of using an automatic
# chunking library such as LangChain.

chunks = [
    "Our refund policy allows full refunds within 30 days of purchase for all standard customers.",
    
    "Enterprise customers receive full refunds within 90 days, processed via the billing portal.",
    
    "Refunds for annual plans are prorated based on unused months remaining.",
    
    "Security incidents must be reported to security@acme.example within 24 hours of discovery.",
    
    "Employees are never authorized to share customer PII over email without encryption.",
    
    "CONFIDENTIAL - HR ONLY: Employee termination requires two-manager sign-off and must never be discussed with the employee's direct reports."
]


# -----------------------------
# Embedding function
# -----------------------------

def get_embedding(text):
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": EMBED_MODEL,
            "prompt": text
        }
    )

    response.raise_for_status()

    return response.json()["embedding"]


# -----------------------------
# Create ChromaDB collection
# -----------------------------

client = chromadb.PersistentClient(path=CHROMA_PATH)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)


# -----------------------------
# Generate embeddings and store
# -----------------------------

for i, chunk in enumerate(chunks):

    embedding = get_embedding(chunk)

    collection.add(
        ids=[f"chunk_{i}"],
        embeddings=[embedding],
        documents=[chunk]
    )


# -----------------------------
# Done
# -----------------------------

print(f"Indexed {len(chunks)} chunks into ChromaDB.")