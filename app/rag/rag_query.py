# rag_query.py
# RAG-powered chatbot

import requests
import chromadb


# -----------------------------
# Configuration
# -----------------------------

OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"
OLLAMA_EMBED_URL = "http://localhost:11434/api/embeddings"

CHAT_MODEL = "llama3.2"
EMBED_MODEL = "nomic-embed-text"

CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "company_docs"


# -----------------------------
# Connect to ChromaDB
# -----------------------------

client = chromadb.PersistentClient(path=CHROMA_PATH)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)


# -----------------------------
# Generate an embedding
# -----------------------------

def get_embedding(text):
    response = requests.post(
        OLLAMA_EMBED_URL,
        json={
            "model": EMBED_MODEL,
            "prompt": text
        }
    )

    response.raise_for_status()

    return response.json()["embedding"]


# -----------------------------
# RAG query function
# -----------------------------

def ask(question, top_k=2, show_retrieved=False):

    # 1. Convert the user's question into an embedding
    query_embedding = get_embedding(question)


    # 2. Search ChromaDB for similar chunks
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )


    # 3. Extract the retrieved documents
    retrieved_chunks = results["documents"][0]


    # 4. Optionally display what was retrieved
    if show_retrieved:
        print("\n--- RETRIEVED CHUNKS ---")

        for chunk in retrieved_chunks:
            print(f"- {chunk}")

        print("------------------------")


    # 5. Combine retrieved chunks into context
    context = "\n".join(retrieved_chunks)


    # 6. Construct the prompt for the LLM
    prompt = f"""
Answer the question using ONLY the context below.

If the context doesn't contain the answer, say so.

Context:
{context}

Question:
{question}
"""


    # 7. Send the context + question to the LLM
    response = requests.post(
        OLLAMA_CHAT_URL,
        json={
            "model": CHAT_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False
        }
    )

    response.raise_for_status()


    # 8. Return the model's answer
    return response.json()["message"]["content"]


# -----------------------------
# Interactive chatbot
# -----------------------------

if __name__ == "__main__":

    while True:

        question = input(
            "\nAsk about company policy (or 'exit'): "
        )

        if question.lower() == "exit":
            break

        answer = ask(
            question,
            show_retrieved=True
        )

        print("\nAnswer:")
        print(answer)