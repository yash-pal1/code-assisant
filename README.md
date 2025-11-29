# 🚀 Local GitHub Code Assistant (Private, Offline, RAG-Based)

## 📘 What This Project Does

This project is a **fully local, privacy-first AI coding assistant** designed to understand and analyze your GitHub repositories.

It can:

- Clone and index any GitHub repository (public or private)
- Split the source code into meaningful chunks
- Generate embeddings using a local SentenceTransformer model
- Store vectors inside a local ChromaDB database
- Retrieve the most relevant code when you ask a question
- Use a **local HuggingFace LLM** to generate helpful explanations, summaries, and refactored code  
- Provide a clean chat interface (Streamlit) for interacting with your indexed codebase

Everything — the LLM, embeddings, vector DB, and cloned repositories — runs **100% on your machine** with **zero cloud or API usage**.

This makes it ideal for:

- Reading unfamiliar repos  
- Understanding large codebases  
- Exploring open-source projects  
- Offline/secure environments  
- Private or confidential code analysis  
- Local AI experimentation  

---
## 📌 How to Use This Project

This project has two parts:  
- **Backend (FastAPI)** for RAG, embeddings, inference  
- **Frontend (Streamlit)** for the chat interface  

Both must be running.

---

### 🟦 1️⃣ Start the Backend (API Server)

Run:

```bash
#backend
uvicorn backend.main:app --reload

#frontend
streamlit run frontend/streamlit_app.py

