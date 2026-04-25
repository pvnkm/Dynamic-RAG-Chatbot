from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import uuid
import os
from rag_pipeline import get_qa_chain, create_vector_db
from file_processor import process_file

os.makedirs("temp", exist_ok=True)

app = FastAPI()

session_store = {}


class ChatRequest(BaseModel):
    question: str
    session_id: str


def build_question(question: str, chat_history: list) -> str:
    if not chat_history:
        return question

    history_text = "Previous conversation:\n"
    for exchange in chat_history[-5:]:
        history_text += f"Human: {exchange['question']}\n"
        history_text += f"Assistant: {exchange['answer']}\n"

    return f"{history_text}\nCurrent question: {question}"


@app.post("/upload")
async def upload(files: list[UploadFile] = File(...)):
    session_id = str(uuid.uuid4())
    file_paths = []

    try:
        for file in files:
            ext = os.path.splitext(file.filename)[1].lower()
            if ext not in [".pdf", ".txt", ".docx", ".csv"]:
                raise HTTPException(status_code=400, detail=f"File type '{ext}' not supported.")

            content = await file.read()
            if not content:
                raise HTTPException(status_code=400, detail=f"File '{file.filename}' is empty.")

            file_path = f"temp/{session_id}_{file.filename}"
            with open(file_path, "wb") as f:
                f.write(content)
            file_paths.append(file_path)

        docs = process_file(file_paths)
        if not docs:
            raise HTTPException(status_code=400, detail="No content could be extracted.")

        vectordb = create_vector_db(docs)
        session_store[session_id] = {
            "chain": get_qa_chain(vectordb),
            "chat_history": []
        }

        return {
            "session_id": session_id,
            "chunks_created": len(docs)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")
    finally:
        for path in file_paths:
            if os.path.exists(path):
                os.remove(path)


@app.post("/chat")
async def chat(req: ChatRequest):
    session = session_store.get(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found. Please upload your document again.")

    full_question = build_question(req.question, session["chat_history"])
    response = session["chain"].invoke({"query": full_question})
    answer = response.get("result", "No answer generated.")

    session["chat_history"].append({"question": req.question, "answer": answer})

    return {"answer": answer}


@app.post("/reset_memory")
def reset_memory(session_id: str):
    session = session_store.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    session["chat_history"] = []
    return {"message": "Conversation history cleared."}


@app.delete("/session/{session_id}")
def delete_session(session_id: str):
    session_store.pop(session_id, None)
    return {"message": "Session deleted."}