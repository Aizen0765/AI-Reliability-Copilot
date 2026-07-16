from pathlib import Path

DATA_FOLDER = Path("src/rag/data")

def chunk_documents(chunk_size=300):
    chunks = []

    # Read each document
    for file in DATA_FOLDER.glob("*.txt"):
        with open(file, "r", encoding="utf-8") as f:
            content = f.read()

        # Split into chunks
        for i in range(0, len(content), chunk_size):
            chunk = content[i:i + chunk_size]

            chunks.append({
                "source": file.name,
                "chunk": chunk
            })

    return chunks


# Run only if executed directly
if __name__ == "__main__":
    chunks = chunk_documents()

    print("=" * 50)
    print(f"Total Chunks Created: {len(chunks)}")
    print("=" * 50)

    for i, c in enumerate(chunks, start=1):
        print(f"\nChunk {i}")
        print(f"Source: {c['source']}")
        print("-" * 40)
        print(c["chunk"])