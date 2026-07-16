import chromadb
from chromadb.config import Settings

from src.rag.embeddings import EmbeddingModel


class VectorStore:

    def __init__(self):
        self.client = chromadb.PersistentClient(path="./chroma_db")

        self.collection = self.client.get_or_create_collection(
            name="customer_support"
        )

        self.embedding_model = EmbeddingModel()

    def add_documents(self, chunks):

        documents = [chunk["chunk"] for chunk in chunks]
        ids = [f"doc_{i}" for i in range(len(chunks))]
        metadatas = [
            {"source": chunk["source"]}
            for chunk in chunks
        ]

        embeddings = self.embedding_model.embed_documents(documents)

        self.collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )

        print(f"{len(chunks)} chunks stored in ChromaDB.")