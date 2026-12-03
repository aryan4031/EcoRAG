import json
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

RAW_DIR = Path("data/raw")
VECTORSTORE_DIR = Path("vectorstore")


def load_pdf_documents() -> list[Document]:
    """Load all PDF files from data/raw into Document objects with source and page metadata."""
    documents = []
    for pdf_path in sorted(RAW_DIR.glob("*.pdf")):
        reader = PdfReader(str(pdf_path))
        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text()
            if text and text.strip():
                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": pdf_path.stem,
                            "page": page_number,
                        },
                    )
                )
    return documents


def main() -> None:
    VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)
    documents = load_pdf_documents()
    print(f"Pages loaded: {len(documents)}")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Total chunks created: {len(chunks)}")

    serialized_chunks = [
        {
            "page_content": chunk.page_content,
            "metadata": chunk.metadata,
        }
        for chunk in chunks
    ]

    with open(VECTORSTORE_DIR / "chunks.json", "w", encoding="utf-8") as f:
        json.dump(serialized_chunks, f, ensure_ascii=False)

    print("Vectorstore chunks saved successfully!")
    print(f"Saved to: {VECTORSTORE_DIR / 'chunks.json'}")


if __name__ == "__main__":
    main()
