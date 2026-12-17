
import chromadb
from sentence_transformers import SentenceTransformer

from src.rag.ingestion import load_documents, split_documents


# Load embedding model
embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

# Initialize persistent ChromaDB storage
client = chromadb.PersistentClient(
    path="data/processed/chroma_db"
)

collection = client.get_or_create_collection(
    name="geoguide_locations",
    metadata={"hnsw:space": "cosine"}
)


def index_documents():
    documents = load_documents()
    chunks = split_documents(documents)

    if not chunks:
        print("No documents found to index.")
        return

    ids = []
    texts = []
    embeddings = []
    metadatas = []

    for index, chunk in enumerate(chunks):
        ids.append(
            f"{chunk['source']}_{chunk['chunk_id']}"
        )

        texts.append(chunk["content"])

        embeddings.append(
            embedding_model.encode(
                chunk["content"]
            ).tolist()
        )

        metadatas.append({
            "source": chunk["source"],
            "category": chunk["category"],
            "chunk_id": chunk["chunk_id"]
        })

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"Successfully indexed {len(chunks)} chunks.")


def search_knowledge(query, top_k=3):
    query_embedding = embedding_model.encode(
        query
    ).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count())
    )

    retrieved_chunks = []

    if not results["documents"]:
        return retrieved_chunks

    for index, document in enumerate(results["documents"][0]):
        retrieved_chunks.append({
            "content": document,
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

    return retrieved_chunks


if __name__ == "__main__":
    index_documents()

    results = search_knowledge(
        "Where is Makerere University?"
    )

    for result in results:
        print("\nRetrieved:", result["metadata"]["source"])
        print("Distance:", result["distance"])
        print("Content:", result["content"])
