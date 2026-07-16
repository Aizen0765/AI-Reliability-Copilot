from src.rag.rag_pipeline import RAGPipeline

rag = RAGPipeline()

questions = [
    "How can I track my order?",
    "When will I get my refund?",
    "What is the return policy?",
    "How long does shipping take?"
]

for question in questions:

    result = rag.ask(question)

    print("=" * 70)
    print("Question:")
    print(result["question"])

    print("\nAnswer:")
    print(result["answer"])

    print("\nRetrieved Context:")
    print(result["context"])

    print("\nRetrieved Source:")
    print(result["source"]["source"])

    print("=" * 70)