from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter

PROCESSED_DIR = Path("data/processed")

documents = []

for file_path in PROCESSED_DIR.glob("*.txt"):
    text = file_path.read_text(encoding="utf-8")

    documents.append({
        "source": file_path.name,
        "text": text
    })

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)

all_chunks = []

for document in documents:
    chunks = text_splitter.split_text(document["text"])

    for i, chunk in enumerate(chunks):
        all_chunks.append({
            "source": document["source"],
            "chunk_id": i,
            "text": chunk
        })

print(f"Documents loaded: {len(documents)}")
print(f"Total chunks created: {len(all_chunks)}")

for chunk in all_chunks[:3]:
    print("\n" + "=" * 60)
    print("SOURCE:", chunk["source"])
    print("CHUNK:", chunk["chunk_id"])
    print(chunk["text"][:500])