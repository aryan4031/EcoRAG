# ♻️ EcoRAG — AI-Powered Sustainable Waste Management

EcoRAG is an AI-powered waste management assistant designed to help users understand the correct way to segregate and dispose of everyday waste.

The project combines **Retrieval-Augmented Generation (RAG)** with **FAISS vector search, HuggingFace embeddings, and Google Gemini** to provide useful waste-disposal guidance based on a curated environmental knowledge base.

EcoRAG also supports **image-based waste identification**. Users can upload an image of a waste item, and the system uses Gemini's vision capabilities to identify the item and then provide appropriate disposal guidance through the RAG pipeline.

The goal of the project is to make waste-management information easier to access while encouraging responsible and sustainable disposal practices.

---

## 🌱 Why EcoRAG?

Improper waste segregation and disposal is a common environmental problem. People often know that an item should be disposed of properly but may not know **which category it belongs to or what disposal method should be followed**.

For example:

- Should a banana peel go into wet waste?
- Can a pizza box be recycled?
- Where should an old battery be disposed of?
- How should an old mobile phone be handled?
- What should be done with electronic waste?

EcoRAG provides a simple interface where users can ask these questions and receive practical guidance.

Instead of relying only on the general knowledge of a language model, EcoRAG retrieves relevant information from its knowledge base before generating the response.

---

## 🎯 Objectives

The main objectives of EcoRAG are:

- To provide simple and accessible waste-disposal guidance.
- To help users understand different waste categories.
- To encourage proper waste segregation at the source.
- To promote responsible recycling and disposal practices.
- To reduce incorrect disposal of electronic and hazardous waste.
- To demonstrate the practical use of Retrieval-Augmented Generation.
- To combine text-based AI with image-based waste identification.
- To use AI technology to address a real-world sustainability problem.

---

## ✨ Key Features

### 💬 1. Ask EcoRAG

Users can ask natural-language questions related to waste management.

For example:

> How should I dispose of an old battery?

EcoRAG retrieves relevant information from its environmental knowledge base and uses Gemini to generate a structured response.

The response provides information such as:

- Waste category
- Reason for classification
- Handling/disposal method
- Source information

---

### ♻️ 2. Identify Waste from an Image

EcoRAG allows users to upload an image of a waste item.

The system uses Gemini's image understanding capability to identify the main waste item.

For example:

```text
Image
  ↓
Gemini Vision
  ↓
Plastic Water Bottle
  ↓
EcoRAG
  ↓
Disposal Guidance