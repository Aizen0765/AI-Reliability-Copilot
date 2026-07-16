from src.rag.retriever import Retriever
from src.rag.generator import Generator


class RAGPipeline:

    def __init__(self):
        self.retriever = Retriever()
        self.generator = Generator()

    def ask(self, question, top_k=2):

        # Retrieve relevant chunks
        results = self.retriever.search(question, top_k=top_k)

        # Combine retrieved text into one context
        context = "\n\n".join(results["documents"][0])

        # Generate answer
        answer = self.generator.generate(question, context)

        return {
            "question": question,
            "answer": answer,
            "context": results["documents"][0],
            "sources": results["metadatas"][0]
        }