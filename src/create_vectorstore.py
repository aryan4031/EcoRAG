import json
import os
import time
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from google import genai
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is not set.")

RAW_DIR = Path("data/raw")
VECTORSTORE_DIR = Path("vectorstore")
EMBEDDING_MODEL = "gemini-embedding-001"
BATCH_SIZE = 25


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


def embed_texts(client: genai.Client, texts: list[str]) -> np.ndarray:
    """Embed texts in batches using Gemini embeddings with 429 rate-limit retry."""
    all_vectors = []
    for start in range(0, len(texts), BATCH_SIZE):
        batch = texts[start : start + BATCH_SIZE]
        while True:
            try:
                response = client.models.embed_content(model=EMBEDDING_MODEL, contents=batch)
                for item in response.embeddings:
                    all_vectors.append(item.values)
                print(f"Embedded {min(start + BATCH_SIZE, len(texts))}/{len(texts)} chunks", flush=True)
                break
            except Exception as exc:
                msg = str(exc)
                if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
                    print(f"Rate limit hit at chunk {start}, waiting 62s...", flush=True)
                    time.sleep(62)
                else:
                    raise
        if start + BATCH_SIZE < len(texts):
            time.sleep(15)

    matrix = np.array(all_vectors, dtype=np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1.0, norms)
    return matrix / norms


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

    client = genai.Client(api_key=GEMINI_API_KEY)
    texts = [chunk.page_content for chunk in chunks]
    embeddings = embed_texts(client, texts)

    serialized_chunks = [
        {
            "page_content": chunk.page_content,
            "metadata": chunk.metadata,
        }
        for chunk in chunks
    ]

    with open(VECTORSTORE_DIR / "chunks.json", "w", encoding="utf-8") as f:
        json.dump(serialized_chunks, f, ensure_ascii=False)

    np.savez_compressed(VECTORSTORE_DIR / "embeddings.npz", embeddings=embeddings)

    print("Vector database created successfully!")
    print(f"Saved to: {VECTORSTORE_DIR}")


if __name__ == "__main__":
    main()
