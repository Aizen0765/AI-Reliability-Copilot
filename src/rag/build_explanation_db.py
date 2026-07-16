from pathlib import Path
import chromadb

from src.rag.embeddings import EmbeddingModel


def build_explanation_db():

    embedding_model = EmbeddingModel()

    client = chromadb.PersistentClient(path="./chroma_db")

    # Create a separate collection for explanation knowledge
    collection = client.get_or_create_collection(
        name="evaluation_knowledge"
    )

    data_folder = Path("src/rag/evaluation_data")

    documents = []
    metadatas = []
    ids = []

    count = 0

    for file in data_folder.glob("*.txt"):

        text = file.read_text(encoding="utf-8")

        documents.append(text)

        metadatas.append({
            "source": file.name
        })

        ids.append(f"eval_{count}")

        count += 1

    embeddings = embedding_model.embed_documents(documents)

    # Remove old data if this script is run again
    try:
        existing = collection.get()

        if existing["ids"]:
            collection.delete(ids=existing["ids"])
    except Exception:
        pass

    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings.tolist(),
        metadatas=metadatas
    )

    print("=" * 60)
    print("Evaluation Knowledge Base Created Successfully!")
    print(f"Documents Added : {len(documents)}")
    print(f"Collection Name : evaluation_knowledge")
    print("=" * 60)


if __name__ == "__main__":
    build_explanation_db()