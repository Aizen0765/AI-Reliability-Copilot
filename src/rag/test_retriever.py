from src.rag.retriever import Retriever

retriever = Retriever()

queries = [
    "How can I track my order?",
    "What is the return policy?",
    "When will I get my refund?",
    "How long does shipping take?"
]

for query in queries:

    print("=" * 60)
    print("Query:", query)

    results = retriever.search(query, top_k=2)

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    print("\nTop Results:\n")

    for i, (doc, meta) in enumerate(zip(documents, metadatas), start=1):
        print(f"Result {i}")
        print("Source:", meta["source"])
        print(doc)
        print("-" * 50)