from src.rag.explanation_retriever import ExplanationRetriever

retriever = ExplanationRetriever()

queries = [
    "tool_switch_due_to_ambiguity",
    "completion_collapse",
    "tool_call_failed",
    "high_risk_regression"
]

for query in queries:

    print("=" * 60)
    print("Query:", query)

    results = retriever.search(query, top_k=1)

    document = results["documents"][0][0]
    metadata = results["metadatas"][0][0]

    print("\nRetrieved File:")
    print(metadata["source"])

    print("\nRetrieved Content:\n")
    print(document)

    print("=" * 60)