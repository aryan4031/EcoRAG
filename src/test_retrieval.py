from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings


embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

vectorstore = FAISS.load_local(
    "vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)


question = "bold mobile phone e-waste electronic equipment collection recycling consumer"

results = vectorstore.similarity_search_with_score(
    question,
    k=6
)


for i, (document, score) in enumerate(results, start=1):

    print("\n" + "=" * 70)
    print("RESULT:", i)
    print("SCORE:", score)
    print("SOURCE:", document.metadata.get("source"))
    print("-" * 70)
    print(document.page_content[:1000])