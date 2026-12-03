import base64
import json
import math
import os
import re
from collections import Counter
from io import BytesIO
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is not set.")

client = genai.Client(api_key=GEMINI_API_KEY)

GEMINI_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.6-flash",
]

VECTORSTORE_DIR = Path(__file__).resolve().parent.parent / "vectorstore"

with open(VECTORSTORE_DIR / "chunks.json", "r", encoding="utf-8") as f:
    _chunks = json.load(f)


def _tokenize(text: str) -> list[str]:
    """Lowercase alphanumeric tokenizer for BM25 retrieval."""
    return re.findall(r"[a-z0-9]+", text.lower())


# Precompute BM25 index in memory at startup
_doc_tokens = [_tokenize(chunk["page_content"]) for chunk in _chunks]
_doc_freqs = [Counter(tokens) for tokens in _doc_tokens]
_doc_lengths = [len(tokens) for tokens in _doc_tokens]
_avg_doc_len = sum(_doc_lengths) / max(len(_doc_lengths), 1)

_df: Counter[str] = Counter()
for freqs in _doc_freqs:
    for term in freqs:
        _df[term] += 1

_num_docs = len(_chunks)
_idf = {
    term: math.log(1 + (_num_docs - freq + 0.5) / (freq + 0.5))
    for term, freq in _df.items()
}


def _create_interaction(input_data):
    """Call Gemini interactions API with fallback across available models on 503/429."""
    last_error = None
    for model in GEMINI_MODELS:
        try:
            return client.interactions.create(model=model, input=input_data)
        except Exception as exc:
            msg = str(exc).lower()
            if any(code in msg for code in ("503", "service_unavailable", "429", "resource_exhausted")):
                last_error = exc
                continue
            raise
    raise last_error


def _similarity_search(query: str, k: int = 6, k1: float = 1.5, b: float = 0.75) -> list[dict]:
    """Return the top-k most relevant policy chunks using BM25 scoring."""
    query_tokens = _tokenize(query)
    if not query_tokens:
        return _chunks[:k]

    scores = []
    for idx, freqs in enumerate(_doc_freqs):
        doc_len = _doc_lengths[idx]
        score = 0.0
        for term in query_tokens:
            tf = freqs.get(term, 0)
            if tf == 0:
                continue
            idf = _idf.get(term, 0.0)
            denom = tf + k1 * (1 - b + b * (doc_len / _avg_doc_len))
            score += idf * (tf * (k1 + 1)) / denom
        scores.append((score, idx))

    scores.sort(key=lambda item: item[0], reverse=True)
    return [_chunks[idx] for _, idx in scores[:k]]


def expand_query(question: str) -> str:
    """Expand user query with domain keywords to improve policy document retrieval."""
    q = question.lower()
    keywords = []

    if any(word in q for word in [
        "banana", "vegetable", "fruit", "food",
        "peel", "kitchen", "leftover", "food waste"
    ]):
        keywords.extend([
            "organic waste", "biodegradable waste", "wet waste",
            "source segregation", "composting"
        ])

    if any(word in q for word in [
        "plastic", "bottle", "polythene", "wrapper", "packet"
    ]):
        keywords.extend([
            "non-biodegradable waste", "dry waste",
            "recyclable waste", "source segregation"
        ])

    if any(word in q for word in [
        "electronic", "e-waste", "ewaste", "laptop", "mobile",
        "phone", "smartphone", "charger", "computer", "earphone",
        "tablet", "printer", "keyboard", "mouse"
    ]):
        keywords.extend([
            "e-waste", "electrical and electronic equipment", "consumer",
            "collection", "collection centre", "producer", "refurbisher",
            "registered recycler", "channelised", "safe disposal"
        ])

    if any(word in q for word in [
        "electronic", "laptop", "mobile", "charger", "computer", "earphone"
    ]):
        keywords.extend([
            "electronic waste", "e-waste", "special handling", "authorized recycler"
        ])

    if keywords:
        return f"{question} {' '.join(keywords)}"
    return question


def identify_waste(image) -> str:
    """Identify the main household waste item in a PIL Image using Gemini vision."""
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    image_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

    prompt = """
You are a waste identification assistant.

Look at the provided image and identify the main household waste item.

Return ONLY the item name in a short phrase.

Examples:
banana peel
plastic water bottle
cardboard box
glass bottle
used battery
aluminium can
food leftovers
paper cup

Do not explain anything.
Do not classify the waste.
Do not provide disposal instructions.
Only return the item name.
"""

    interaction = _create_interaction(
        [
            {
                "type": "image",
                "data": image_base64,
                "mime_type": "image/png",
            },
            {
                "type": "text",
                "text": prompt,
            },
        ]
    )

    return interaction.output_text.strip()


def ask_ecorag(question: str) -> str:
    """Retrieve relevant policy context and generate waste-segregation guidance."""
    search_query = expand_query(question)

    if any(word in question.lower() for word in [
        "electronic", "e-waste", "ewaste", "mobile", "phone",
        "smartphone", "laptop", "computer", "charger", "tablet",
        "printer", "keyboard", "mouse", "earphone"
    ]):
        results = _similarity_search(search_query, k=12)
    else:
        results = _similarity_search(search_query, k=6)

    context_parts = []
    for result in results:
        metadata = result.get("metadata", {})
        source = metadata.get("source", "Unknown source")
        page = metadata.get("page", "Unknown")
        context_parts.append(
            f"Source: {source}\n"
            f"Page: {page}\n"
            f"{result['page_content']}"
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
You are EcoRAG, an AI assistant for household waste segregation.

Answer the user's question using ONLY the policy context provided below.

Do not invent waste-management rules.

Use the policy terminology in the context to classify common household
items when the relationship is clear.

For example, if the policy describes biodegradable or wet waste and the
user asks about a common organic food item such as a fruit peel, you may
classify it as biodegradable/wet waste because it clearly belongs to
that category.

If the context does not contain enough information, say:

"I could not find a clear rule for this item in the available policy documents."

For waste-related questions, use this format:

Category:
Why:
Handling:
Source:

Be especially careful with hazardous waste.

Policy context:
----------------
{context}
----------------

User question:
{question}
"""

    interaction = _create_interaction(prompt)
    return interaction.output_text


if __name__ == "__main__":
    print("\nEcoRAG is ready!")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("Ask EcoRAG: ")
        if question.lower() == "exit":
            break
        try:
            answer = ask_ecorag(question)
            print("\n" + "=" * 60)
            print(answer)
            print("=" * 60 + "\n")
        except Exception as e:
            print("\nError:", e)
