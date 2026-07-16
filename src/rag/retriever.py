from src.rag.embeddings import EmbeddingModel
import chromadb


class Retriever:

    def __init__(self):
        self.embedding_model = EmbeddingModel()

        self.client = chromadb.PersistentClient(path="./chroma_db")

        self.collection = self.client.get_or_create_collection(
            name="customer_support"
        )

    def search(self, query, top_k=3):

        query_embedding = self.embedding_model.embed_query(query)

        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k
        )

        return results