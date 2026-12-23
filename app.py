import streamlit as st
from google import genai
from google.genai import types

from db import (
    add_message,
    create_session,
    get_messages,
    init_db,
    list_sessions,
    update_session_title,
)
from prompts import LANGUAGES, SUBJECTS, build_quiz_prompt, build_tutor_prompt

# --- Inbuilt Gemini Configuration (Local testing only; clear before public GitHub push) ---
INBUILT_GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"
INBUILT_GEMINI_MODEL = "gemini-3.5-flash-lite"

init_db()

st.set_page_config(
    page_title="CLASS 10 AI MENTOR",
    page_icon="🎓",
    layout="wide",
)

# --- Clean White + Gemini-Style Typography ---
st.markdown(
    """
    <style>
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"],
        [data-testid="stBottom"],
        [data-testid="stBottom"] > div {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
        }
        [data-testid="stSidebar"] {
            background-color: #F8FAFC !important;
            border-right: 1px solid #E2E8F0 !important;
        }
        [data-testid="stSidebar"] * {
            color: #0F172A !important;
        }
        .gemini-header {
            max-width: 780px;
            margin: 0.4rem auto 1rem auto;
            padding: 0.25rem 0;
        }
        .gemini-title {
            font-size: 1.55rem;
            font-weight: 600;
            color: #0F172A;
            margin: 0;
        }
        .gemini-meta {
            color: #475569;
            font-size: 0.9rem;
            margin-top: 0.2rem;
        }
        [data-testid="stChatMessage"] {
            background-color: transparent !important;
            border: none !important;
            box-shadow: none !important;
            padding: 0.5rem 0 !important;
        }
        [data-testid="stChatMessage"] p,
        [data-testid="stChatMessage"] li,
        [data-testid="stChatMessage"] span,
        [data-testid="stChatMessage"] h1,
        [data-testid="stChatMessage"] h2,
        [data-testid="stChatMessage"] h3,
        [data-testid="stChatMessage"] strong {
            color: #0F172A !important;
            font-size: 1rem !important;
            line-height: 1.72 !important;
        }
        [data-testid="stChatMessage"] code {
            color: #1E3A8A !important;
            background-color: #F1F5F9 !important;
            padding: 0.12rem 0.35rem;
            border-radius: 6px;
        }
        .stButton > button {
            border-radius: 999px !important;
            border: 1px solid #CBD5E1 !important;
            background-color: #FFFFFF !important;
            color: #1E3A8A !important;
            font-weight: 500 !important;
        }
        .stButton > button:hover {
            border-color: #1E3A8A !important;
            background-color: #EFF6FF !important;
        }
        /* Sidebar Selectboxes (Subjects & Language) */
        [data-testid="stSidebar"] [data-baseweb="select"] > div,
        [data-testid="stSidebar"] [data-baseweb="select"] span,
        [data-testid="stSidebar"] [data-baseweb="select"] input {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
            border-color: #CBD5E1 !important;
        }
        [data-testid="stSidebar"] [data-baseweb="select"] svg {
            fill: #0F172A !important;
        }
        /* Dropdown Menu Popover */
        [data-testid="stPopover"],
        [data-baseweb="popover"],
        [data-baseweb="popover"] > div,
        [data-baseweb="menu"],
        ul[role="listbox"],
        li[role="option"] {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
        }
        li[role="option"]:hover,
        li[role="option"][aria-selected="true"] {
            background-color: #EFF6FF !important;
            color: #1E3A8A !important;
            -webkit-text-fill-color: #1E3A8A !important;
        }
        /* Chat Input Box: Crisp White Background + Dark Text */
        [data-testid="stChatInput"],
        [data-testid="stChatInput"] > div,
        [data-testid="stChatInput"] form,
        [data-testid="stChatInput"] [data-baseweb="textarea"],
        [data-testid="stChatInput"] [data-baseweb="base-input"],
        [data-testid="stChatInput"] textarea {
            background-color: #FFFFFF !important;
            background: #FFFFFF !important;
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
            caret-color: #1E3A8A !important;
            border-color: #CBD5E1 !important;
        }
        [data-testid="stChatInput"] textarea::placeholder {
            color: #64748B !important;
            -webkit-text-fill-color: #64748B !important;
            opacity: 1 !important;
        }
        [data-testid="stChatInput"] button {
            background-color: #1E3A8A !important;
            color: #FFFFFF !important;
            border-radius: 999px !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def generate_gemini_response(contents, system_instruction: str) -> str:
    key = INBUILT_GEMINI_API_KEY.strip()
    if not key or key == "YOUR_GEMINI_API_KEY_HERE":
        return "કૃપા કરીને `app.py` માં quotes (`\"...\"`) ની અંદર `INBUILT_GEMINI_API_KEY` મૂકો."

    client = genai.Client(api_key=key)
    models_to_try = [INBUILT_GEMINI_MODEL, "gemini-3.5-flash-lite"]
    last_error = None

    for model_id in dict.fromkeys(models_to_try):
        try:
            resp = client.models.generate_content(
                model=model_id,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.3,
                ),
            )
            return resp.text or "જવાબ જનરેટ થઈ શક્યો નથી."
        except Exception as exc:
            last_error = exc

    return f"Gemini API Error: `{last_error}`"


# --- Sidebar ---
with st.sidebar:
    st.markdown("### 🎓 CLASS 10 AI MENTOR")
    subject = st.selectbox("Subjects", SUBJECTS)
    language = st.selectbox("Language", LANGUAGES)

    if st.button("➕ New Chat", use_container_width=True):
        new_id = create_session("New Class 10 Chat", subject, language)
        st.session_state.current_session_id = new_id
        st.rerun()

    st.divider()
    st.markdown("### 💬 Chat History")
    sessions = list_sessions()
    if "current_session_id" not in st.session_state:
        st.session_state.current_session_id = (
            sessions[0]["id"]
            if sessions
            else create_session("New Class 10 Chat", subject, language)
        )
        sessions = list_sessions()

    for s in sessions[:15]:
        prefix = "▸ " if s["id"] == st.session_state.current_session_id else ""
        if st.button(f"{prefix}{s['title']}", key=f"sess_{s['id']}", use_container_width=True):
            st.session_state.current_session_id = s["id"]
            st.rerun()

# --- Header & Actions ---
st.markdown(
    f"""
    <div class="gemini-header">
        <div class="gemini-title">CLASS 10 AI MENTOR</div>
        <div class="gemini-meta">Class 10 Virtual Teacher • {subject} • {language}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2, col3 = st.columns(3)
explain_simply_clicked = col1.button("💡 Explain Simply", use_container_width=True)
generate_quiz_clicked = col2.button("📝 Generate Quiz", use_container_width=True)
clear_chat_clicked = col3.button("🧹 Clear Chat", use_container_width=True)

session_id = st.session_state.current_session_id
messages = get_messages(session_id)

if clear_chat_clicked:
    new_id = create_session("New Class 10 Chat", subject, language)
    st.session_state.current_session_id = new_id
    st.rerun()

# --- Render Chat History ---
for msg in messages:
    avatar = "✨" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# --- Extra Actions ---
if explain_simply_clicked and messages:
    last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), None)
    if last_user:
        prompt_q = f"Explain this simply for Class 10: {last_user}"
        add_message(session_id, "user", prompt_q)
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt_q)
        with st.chat_message("assistant", avatar="✨"):
            with st.spinner("Simplifying..."):
                ans = generate_gemini_response(
                    prompt_q, build_tutor_prompt(subject, language, simple_mode=True)
                )
                st.markdown(ans)
                add_message(session_id, "assistant", ans)
        st.rerun()

if generate_quiz_clicked:
    context_text = (
        "\n".join(f"{m['role']}: {m['content']}" for m in messages[-6:])
        or f"Class 10 {subject}"
    )
    quiz_q = f"Generate a 5-MCQ practice quiz ({subject})"
    add_message(session_id, "user", quiz_q)
    with st.chat_message("user", avatar="👤"):
        st.markdown(quiz_q)
    with st.chat_message("assistant", avatar="✨"):
        with st.spinner("Creating quiz..."):
            quiz_ans = generate_gemini_response(
                build_quiz_prompt(subject, context_text, language),
                "You are a Class 10 exam setter. Follow the requested format strictly.",
            )
            st.markdown(quiz_ans)
            add_message(session_id, "assistant", quiz_ans)
    st.rerun()

# --- Main Question Input ---
user_input = st.chat_input("Ask any question from Class 10...")
if user_input:
    if not messages:
        update_session_title(session_id, user_input)
    add_message(session_id, "user", user_input)
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)

    with st.chat_message("assistant", avatar="✨"):
        with st.spinner("Thinking..."):
            history_turns = [
                types.Content(
                    role="model" if m["role"] == "assistant" else "user",
                    parts=[types.Part.from_text(text=m["content"])],
                )
                for m in (messages + [{"role": "user", "content": user_input}])[-8:]
            ]
            reply = generate_gemini_response(
                history_turns, build_tutor_prompt(subject, language, simple_mode=False)
            )
            st.markdown(reply)
            add_message(session_id, "assistant", reply)
    st.rerun()