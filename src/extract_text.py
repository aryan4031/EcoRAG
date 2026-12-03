from pathlib import Path
from pypdf import PdfReader

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

pdf_files = [
    "Rajasthan_SWM_Policy_2016.pdf",
    "Ajmer_SWM_Byelaws_2024.pdf"
]

for pdf_name in pdf_files:
    pdf_path = RAW_DIR / pdf_name

    print(f"\nProcessing: {pdf_name}")

    reader = PdfReader(str(pdf_path))

    all_text = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if text:
            all_text.append(
                f"\n--- Page {page_number} ---\n{text}"
            )

    output_name = pdf_path.stem + ".txt"
    output_path = PROCESSED_DIR / output_name

    output_path.write_text(
        "\n".join(all_text),
        encoding="utf-8"
    )

    print(f"Pages: {len(reader.pages)}")
    print(f"Saved: {output_path}")

print("\nText extraction completed.")