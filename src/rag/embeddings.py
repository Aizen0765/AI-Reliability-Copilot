from sentence_transformers import SentenceTransformer


class EmbeddingModel:
    """
    Loads the BAAI BGE Small embedding model and
    provides a method to convert text into embeddings.
    """

    def __init__(self):
        self.model = SentenceTransformer("BAAI/bge-small-en-v1.5")

    def embed_documents(self, documents):
        """
        Convert a list of documents into embeddings.
        """
        return self.model.encode(
            documents,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

    def embed_query(self, query):
        """
        Convert a single query into an embedding.
        """
        return self.model.encode(
            query,
            convert_to_numpy=True,
            normalize_embeddings=True
        )