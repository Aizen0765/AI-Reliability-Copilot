from src.rag.retriever import Retriever
from src.rag.generator import Generator


class RAGPipeline:

    def __init__(self):
        self.retriever = Retriever()
        self.generator = Generator()

    def ask(self, question, top_k=1):

        # Retrieve the most relevant chunk
        results = self.retriever.search(question, top_k=top_k)

        # Use only the best matching chunk
        context = results["documents"][0][0]

        # -------------------------------
        # DEBUG (Temporary)
        # -------------------------------
        print("\n========================================")
        print("Question:")
        print(question)

        print("\nRetrieved Context:")
        print(context)

        print("========================================\n")

        # Generate answer
        answer = self.generator.generate(question, context)

        return {
            "question": question,
            "answer": answer,
            "context": context,
            "source": results["metadatas"][0][0]
        }