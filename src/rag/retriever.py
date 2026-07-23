from src.rag.embeddings import EmbeddingModel
import chromadb
import os

class Retriever:

    def __init__(self):
        self.embedding_model = EmbeddingModel()
        _project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.client = chromadb.PersistentClient(path=os.path.join(_project_root, "chroma_db"))
        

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