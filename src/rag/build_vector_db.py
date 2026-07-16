from src.rag.loader import load_documents
from src.rag.chunker import chunk_documents
from src.rag.vector_store import VectorStore

# Load documents
documents = load_documents()

# Create chunks
chunks = chunk_documents()

# Create vector database
db = VectorStore()

# Add chunks to database
db.add_documents(chunks)

print("\n✅ Vector database built successfully!")