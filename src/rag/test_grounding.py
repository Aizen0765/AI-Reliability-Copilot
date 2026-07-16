from src.rag.rag_pipeline import RAGPipeline
from src.rag.grounding import GroundedExplanation

# Initialize
rag = RAGPipeline()
grounding = GroundedExplanation()

# Test question
question = "When will I get my refund?"

# Get RAG result
result = rag.ask(question)

# Generate grounded explanation
explanation = grounding.explain(result)

print("=" * 70)
print("Question:")
print(explanation["question"])

print("\nAnswer:")
print(explanation["answer"])

print("\nSources Used:")
for source in explanation["sources"]:
    print("-", source)

print("\nConfidence:")
print(explanation["confidence"])

print("\nRetrieved Context:")
print("-" * 70)

for context in explanation["retrieved_context"]:
    print(context)
    print("-" * 70)