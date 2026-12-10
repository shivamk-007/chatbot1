# Data Analysis Knowledge-Based Chatbot (Streamlit + Gemini)
from pathlib import Path
import os

import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Data Analysis Chatbot", page_icon="📊")

BASE_DIR = Path(__file__).parent
DEFAULT_MODEL = "gemini-3.5-flash-lite"

SYSTEM_PROMPT = """You are a friendly, practical data analysis assistant.
Answer the user's question using the knowledge base below as your primary source.
Rules:
- Explain jargon the first time it appears and keep answers clear and concise.
- If the question is outside the knowledge base, say so briefly, then give a general
  best-effort answer and label it as such.
- For tool-specific syntax (pandas, SQL dialects), mention that syntax can vary by
  version or database system.
- If the question is ambiguous, ask one short clarifying question.
- Never present statistical results as proof of causation.
"""


def get_secret(name, default=None):
    """Read from Streamlit secrets first, then environment variables."""
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass
    return os.environ.get(name, default)


@st.cache_data
def load_manual() -> str:
    return (BASE_DIR / "knowledge_base.txt").read_text(encoding="utf-8")


@st.cache_resource
def get_client(api_key: str):
    return genai.Client(api_key=api_key)


api_key = get_secret("GEMINI_API_KEY")
model_name = get_secret("GEMINI_MODEL", DEFAULT_MODEL)

# ---------- UI ----------
st.title("📊 Data Analysis Chatbot")
st.caption("Ask me anything about data analysis, statistics, SQL, Python and more.")

with st.sidebar:
    st.header("Options")
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()
    with st.expander("View knowledge base"):
        st.text(load_manual())

if not api_key:
    st.error(
        "No API key found. Set `GEMINI_API_KEY` in `.streamlit/secrets.toml` "
        "or as an environment variable."
    )
    st.stop()

client = get_client(api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------- Chat ----------
question = st.chat_input("Ask your question")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    # Send recent history so follow-up questions make sense
    history = [
        types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[types.Part(text=m["content"])],
        )
        for m in st.session_state.messages[-10:]
    ]

    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                response = client.models.generate_content(
                    model=model_name,
                    contents=history,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT
                        + "\n\nKNOWLEDGE BASE:\n"
                        + load_manual()
                    ),
                )
            answer = response.text or "Sorry, I couldn't generate an answer."
        except Exception as e:
            answer = f"Something went wrong: {e}"
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
