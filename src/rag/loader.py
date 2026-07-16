from pathlib import Path


def load_documents(data_folder="src/rag/data"):
    """
    Load all .txt files from the data folder.
    Returns a list of dictionaries.
    """

    data_folder = Path(data_folder)
    documents = []

    for file in data_folder.glob("*.txt"):
        with open(file, "r", encoding="utf-8") as f:
            content = f.read()

        documents.append({
            "source": file.name,
            "text": content
        })

    print("=" * 50)
    print(f"Total Documents Loaded: {len(documents)}")
    print("=" * 50)

    return documents


# This part only runs when loader.py is executed directly.
if __name__ == "__main__":

    docs = load_documents()

    for doc in docs:
        print(f"\n📄 {doc['source']}")
        print("-" * 40)
        print(doc["text"])