# 🧠 DocMind — RAG Chatbot

> Upload a document. Ask anything. Get answers strictly from what's inside it.

DocMind is a document Q&A chatbot built from scratch using FastAPI, Streamlit, LangChain, ChromaDB and Groq. It's not a wrapper around ChatGPT — it's a proper RAG (Retrieval-Augmented Generation) pipeline where the LLM is grounded entirely in your uploaded document. If the answer isn't there, it says so.

Built as a hands-on learning project to understand how production RAG systems actually work.

---

## What it looks like

Dark minimal UI. Clean chat interface. Upload from the sidebar, ask in the chat box, get answers that reference your actual document — not hallucinated ones.

---

## How it works (the short version)

1. You upload a file
2. It gets split into chunks and each chunk gets converted into a vector (a list of numbers that captures meaning)
3. Those vectors get stored in ChromaDB in memory
4. When you ask a question, the question also becomes a vector
5. The system finds the 5 most relevant chunks using MMR search
6. Those chunks + your question get sent to LLaMA 3.3 70B via Groq
7. The LLM answers strictly from those chunks — nothing else

The whole thing runs locally except the final LLM call which hits Groq's API.

---

## Tech Stack

| Layer | Tool |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI |
| LLM | LLaMA 3.3 70B via Groq |
| Embeddings | sentence-transformers/all-MiniLM-L6-v2 (local) |
| Vector DB | ChromaDB (in-memory) |
| Orchestration | LangChain |
| Env management | python-dotenv |

---

## Project Structure

```
docmind/
├── app.py              # Streamlit frontend — UI, chat, session management
├── main.py             # FastAPI backend — upload, chat, session endpoints
├── rag_pipeline.py     # Embeddings, vector DB, retriever, QA chain
├── file_processor.py   # File loading, chunking, metadata
├── requirements.txt
└── .env                # Your Groq API key lives here
```

Each file has one job. They're designed to be readable — not clever.

---

## Getting Started

**Step 1 — Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 2 — Get a Groq API key**

Go to [console.groq.com](https://console.groq.com), sign up (free), and grab an API key.

**Step 3 — Add it to your `.env` file**

```
GROQ_API_KEY=your_key_here
```

**Step 4 — Start the backend**

```bash
uvicorn main:app --reload
```

**Step 5 — Start the frontend** (new terminal)

```bash
streamlit run app.py
```

Open `http://localhost:8501` and you're good to go.

---

## Using the App

- Upload a PDF, Word doc, CSV, or text file from the sidebar
- Wait for the "Document indexed!" message — this means chunking and embedding are done
- Type your question in the chat input
- The answer streams word by word, pulled strictly from your document
- Click **Summarize Document** for a quick overview of what's in the file
- Click **Clear Chat** to wipe the conversation but keep the document loaded
- Click **Reset Session** to start completely fresh with a new file

---

## Supported File Types

| Format | Notes |
|---|---|
| `.pdf` | Text-based PDFs only. Scanned/image PDFs won't extract text. |
| `.docx` | Standard Word documents |
| `.txt` | Plain text files |
| `.csv` | Each row treated as a separate document — no splitting applied |

---

## Things worth knowing

**Conversation memory is built in.** The chatbot remembers the last 5 exchanges in a session, so follow-up questions like "why did it drop?" work correctly — it knows what "it" refers to.

**Answers come only from the document.** The LLM is explicitly instructed not to use its own knowledge. If the answer isn't in the uploaded file, it will say "I don't know based on the provided documents" instead of making something up.

**Embeddings run locally.** The sentence-transformer model runs on your machine. No API call, no cost, no internet needed for embedding. Only the final answer generation hits the Groq API.

**Sessions are isolated and in-memory.** Each upload creates a separate session with its own vector store. Resetting a session fully deletes it from the backend — no stale data from previous documents bleeds into new ones. The tradeoff is that sessions don't survive a server restart.

**MMR retrieval.** The retriever uses Maximum Marginal Relevance instead of plain similarity search. It fetches 10 candidate chunks and selects the 5 most diverse and relevant ones — this handles both specific questions ("what is the revenue?") and broad questions ("what is this document about?") better than cosine similarity alone.

---

## API Endpoints

| Method | Endpoint | What it does |
|---|---|---|
| POST | `/upload` | Upload a file, returns session ID and chunk count |
| POST | `/chat` | Ask a question against an active session |
| POST | `/reset_memory` | Clear conversation history, keep document loaded |
| DELETE | `/session/{id}` | Delete a session entirely |

You can test these directly at `http://localhost:8000/docs` — FastAPI auto-generates a Swagger UI.

---

## Known Limitations

- Scanned PDFs (image-based) won't work — the loader can't extract text from images
- Sessions are stored in memory — a server restart means re-uploading your document
- Very large files take longer on first upload since embedding happens locally on CPU
- No authentication — anyone with the URL can use the app

---

## What's next (if you want to extend this)

- **Redis** for persistent sessions that survive restarts
- **User authentication** so each person sees only their own documents
- **RAGAS evaluation** to measure faithfulness and answer relevancy automatically
- **Docker** to containerize and deploy properly
- **File size limits** to prevent large uploads from crashing the server

---

Built to learn RAG. Ended up being something actually useful.