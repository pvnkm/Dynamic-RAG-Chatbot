from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import RetrievalQA
from langchain_classic.memory import ConversationBufferWindowMemory
import os
from dotenv import load_dotenv

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")
if not groq_api_key:
    raise ValueError("GROQ_API_KEY not found in environment variables. Check your .env file.")
 
embedding = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)
 
llm = ChatGroq(
    groq_api_key=groq_api_key,
    model="llama-3.3-70b-versatile",
    temperature=0.1,
    max_tokens=1024,
    timeout=30,
)
 
# Only context and question — chat history is injected into
# the question itself by main.py before calling the chain
prompt = PromptTemplate(
    template="""
You are a strict document assistant.
 
Rules:
1. Answer ONLY from the given context
2. If the answer is not in the context, say "I don't know based on the provided documents"
3. Do NOT use your own knowledge
4. Be concise and specific
5. Use the chat history inside the question to understand follow-up questions
 
Context:
{context}
 
Question:
{question}
 
Answer:
""",
    input_variables=["context", "question"]
)
 
 
def create_vector_db(docs):
    vectordb = Chroma.from_documents(
        documents=docs,
        embedding=embedding
    )
    return vectordb
 
 
def get_qa_chain(vectordb):
    retriever = vectordb.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": 5,
            "fetch_k": 10
        }
    )
 
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        return_source_documents=False,
        chain_type="stuff",
        chain_type_kwargs={"prompt": prompt}
    )
 
    return qa_chain