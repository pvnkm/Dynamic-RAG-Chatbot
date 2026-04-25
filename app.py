import streamlit as st
import requests
import time

st.set_page_config(
    page_title="DocMind | RAG Chatbot",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;500;600;700&family=DM+Sans:wght@300;400;500&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"] {
    background-color: #0d0f12 !important;
    color: #e8e6e1 !important;
    font-family: 'DM Sans', sans-serif !important;
}

#MainMenu, footer, header, [data-testid="stToolbar"] { display: none !important; }
[data-testid="stDecoration"] { display: none !important; }

[data-testid="stSidebar"] {
    background-color: #111318 !important;
    border-right: 1px solid #1e2128 !important;
    padding: 0 !important;
}

[data-testid="stSidebar"] > div {
    padding: 2rem 1.5rem !important;
}

.brand {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 2rem;
    padding-bottom: 1.5rem;
    border-bottom: 1px solid #1e2128;
}

.brand-icon {
    width: 36px;
    height: 36px;
    background: linear-gradient(135deg, #4f8ef7, #a78bfa);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
}

.brand-name {
    font-family: 'Syne', sans-serif !important;
    font-size: 1.3rem;
    font-weight: 700;
    color: #ffffff;
    letter-spacing: -0.02em;
}

.brand-tag {
    font-size: 0.65rem;
    color: #4f8ef7;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    font-weight: 500;
}

.section-label {
    font-size: 0.65rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #4a5060;
    font-weight: 600;
    margin-bottom: 0.6rem;
}

[data-testid="stFileUploader"] {
    background: #161920 !important;
    border: 1px dashed #2a2f3a !important;
    border-radius: 12px !important;
    padding: 0.5rem !important;
    transition: border-color 0.2s !important;
}

[data-testid="stFileUploader"]:hover {
    border-color: #4f8ef7 !important;
}

[data-testid="stFileUploadDropzone"] {
    background: transparent !important;
}

.file-badge {
    display: flex;
    align-items: center;
    gap: 8px;
    background: #161920;
    border: 1px solid #1e2128;
    border-radius: 8px;
    padding: 8px 12px;
    margin-top: 10px;
    font-size: 0.8rem;
    color: #a0a8b8;
}

.file-dot {
    width: 6px;
    height: 6px;
    background: #22c55e;
    border-radius: 50%;
    flex-shrink: 0;
    box-shadow: 0 0 6px #22c55e;
}

[data-testid="stButton"] > button {
    width: 100% !important;
    background: #161920 !important;
    color: #a0a8b8 !important;
    border: 1px solid #1e2128 !important;
    border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    padding: 0.55rem 1rem !important;
    transition: all 0.2s !important;
    text-align: left !important;
    letter-spacing: 0.01em !important;
    margin-bottom: 6px !important;
}

[data-testid="stButton"] > button:hover {
    background: #1e2330 !important;
    border-color: #4f8ef7 !important;
    color: #e8e6e1 !important;
}

[data-testid="stButton"] > button:active {
    transform: scale(0.98) !important;
}

hr {
    border: none !important;
    border-top: 1px solid #1e2128 !important;
    margin: 1.2rem 0 !important;
}

[data-testid="stMain"] {
    background-color: #0d0f12 !important;
}

.block-container {
    padding: 2rem 3rem 6rem 3rem !important;
    max-width: 900px !important;
    margin: 0 auto !important;
}

.page-header {
    margin-bottom: 2.5rem;
    padding-bottom: 1.5rem;
    border-bottom: 1px solid #1e2128;
}

.page-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.8rem;
    font-weight: 700;
    color: #ffffff;
    letter-spacing: -0.03em;
    margin-bottom: 4px;
}

.page-subtitle {
    font-size: 0.85rem;
    color: #4a5060;
    font-weight: 400;
}

.empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 5rem 2rem;
    text-align: center;
}

.empty-icon {
    font-size: 3rem;
    margin-bottom: 1.2rem;
    opacity: 0.4;
}

.empty-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 600;
    color: #4a5060;
    margin-bottom: 0.4rem;
}

.empty-desc {
    font-size: 0.82rem;
    color: #2e3340;
}

[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    padding: 0.3rem 0 !important;
}

[data-testid="stChatMessageContent"] {
    font-size: 0.9rem !important;
    line-height: 1.7 !important;
}

[data-testid="stChatInput"] {
    background: #111318 !important;
    border: 1px solid #1e2128 !important;
    border-radius: 14px !important;
    padding: 0.3rem !important;
}

[data-testid="stChatInput"]:focus-within {
    border-color: #4f8ef7 !important;
    box-shadow: 0 0 0 3px rgba(79,142,247,0.08) !important;
}

[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: #e8e6e1 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.9rem !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #3a4050 !important;
}

[data-testid="stAlert"] {
    border-radius: 10px !important;
    font-size: 0.82rem !important;
    font-family: 'DM Sans', sans-serif !important;
}

[data-testid="stSpinner"] p {
    color: #4a5060 !important;
    font-size: 0.82rem !important;
}

::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #1e2128; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #2a3040; }

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.4; }
}

.status-live {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 0.7rem;
    color: #22c55e;
    font-weight: 500;
}

.status-dot {
    width: 5px;
    height: 5px;
    background: #22c55e;
    border-radius: 50%;
    animation: pulse 2s infinite;
}
</style>
""", unsafe_allow_html=True)


# ── SESSION STATE ──
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_file_name" not in st.session_state:
    st.session_state.uploaded_file_name = None
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None
if "chunks_count" not in st.session_state:
    st.session_state.chunks_count = 0


# ── SIDEBAR ──
with st.sidebar:

    st.markdown("""
    <div class="brand">
        <div class="brand-icon">🧠</div>
        <div>
            <div class="brand-name">DocMind</div>
            <div class="brand-tag">RAG Chatbot</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-label">📁 Document</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Drop your file here",
        accept_multiple_files=False,
        type=["pdf", "csv", "docx", "txt"],
        label_visibility="collapsed"
    )

    if uploaded_file:
        if uploaded_file.name != st.session_state.uploaded_file_name:
            with st.spinner("Indexing document..."):
                try:
                    res = requests.post(
                        "http://127.0.0.1:8000/upload",
                        files=[("files", (uploaded_file.name, uploaded_file.getvalue()))],
                        timeout=60
                    )
                    if res.status_code == 200:
                        data = res.json()
                        st.session_state.session_id = data["session_id"]
                        st.session_state.messages = []
                        st.session_state.uploaded_file_name = uploaded_file.name
                        st.session_state.chunks_count = data["chunks_created"]
                        st.success("Document indexed!")
                    else:
                        error_detail = res.json().get("detail", res.text)
                        st.error(f"Failed: {error_detail}")

                except requests.exceptions.ConnectionError:
                    st.error("Backend offline. Run `uvicorn main:app --reload`")
                except requests.exceptions.Timeout:
                    st.error("Timed out. Try a smaller file.")
        else:
            name = uploaded_file.name
            display_name = name if len(name) <= 24 else name[:21] + "..."
            st.markdown(f"""
            <div class="file-badge">
                <div class="file-dot"></div>
                <span>{display_name}</span>
            </div>
            """, unsafe_allow_html=True)

            if st.session_state.chunks_count:
                st.markdown(f"""
                <div style="font-size:0.72rem; color:#4a5060; margin-top:6px; padding-left:4px;">
                    {st.session_state.chunks_count} chunks indexed
                    <span class="status-live" style="margin-left:8px;">
                        <span class="status-dot"></span> Ready
                    </span>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)

    st.markdown('<div class="section-label" style="margin-top:0.5rem;">⚡ Actions</div>', unsafe_allow_html=True)

    if st.session_state.session_id:
        if st.button("📋  Summarize Document"):
            st.session_state.pending_prompt = "Give me a brief summary of the main topics and key points covered in this document."
            st.rerun()

    if st.button("🧹  Clear Chat"):
        st.session_state.messages = []
        if st.session_state.session_id:
            try:
                # session_id sent as query param to match main.py signature
                requests.post(
                    f"http://127.0.0.1:8000/reset_memory?session_id={st.session_state.session_id}",
                    timeout=10
                )
            except Exception:
                pass
        st.rerun()

    if st.button("🔄  Reset Session"):
        if st.session_state.session_id:
            try:
                requests.delete(
                    f"http://127.0.0.1:8000/session/{st.session_state.session_id}",
                    timeout=10
                )
            except Exception:
                pass
        st.session_state.session_id = None
        st.session_state.messages = []
        st.session_state.uploaded_file_name = None
        st.session_state.pending_prompt = None
        st.session_state.chunks_count = 0
        st.rerun()


# ── MAIN ──
st.markdown("""
<div class="page-header">
    <div class="page-title">Ask your document</div>
    <div class="page-subtitle">Upload a file and start a conversation — answers come strictly from your document</div>
</div>
""", unsafe_allow_html=True)

if not st.session_state.session_id:
    st.markdown("""
    <div class="empty-state">
        <div class="empty-icon">📄</div>
        <div class="empty-title">No document loaded</div>
        <div class="empty-desc">Upload a PDF, Word, CSV or TXT file from the sidebar to get started</div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()


# ── CHAT HISTORY ──
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# ── GET ANSWER ──
def get_answer(prompt):
    with st.chat_message("assistant"):
        message_placeholder = st.empty()

        try:
            with st.spinner(""):
                res = requests.post(
                    "http://127.0.0.1:8000/chat",
                    json={
                        "question": prompt,
                        "session_id": st.session_state.session_id
                    },
                    timeout=60
                )

            if res.status_code == 200:
                data = res.json()
                answer = data.get("answer", "No response")
                answer = answer.replace("\\n", "\n")

                full_text = ""
                for word in answer.split():
                    full_text += word + " "
                    message_placeholder.markdown(full_text + "▌")
                    time.sleep(0.015)

                message_placeholder.markdown(full_text)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            else:
                error_detail = res.json().get("detail", res.text)
                st.error(f"Error: {error_detail}")

        except requests.exceptions.ConnectionError:
            st.error("Cannot reach backend. Is FastAPI running on port 8000?")
        except requests.exceptions.Timeout:
            st.error("Request timed out. The document may be too large.")
        except Exception as e:
            st.error(f"Unexpected error: {str(e)}")


# ── SUMMARIZE BUTTON TRIGGER ──
if st.session_state.pending_prompt:
    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    get_answer(prompt)


# ── CHAT INPUT ──
if prompt := st.chat_input("Ask anything about your document..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    get_answer(prompt)