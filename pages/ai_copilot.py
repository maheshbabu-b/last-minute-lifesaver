import streamlit as st
from database.db import (
    get_tasks_sorted_by_urgency, save_chat_message,
    get_chat_history, clear_chat_history
)
from database.ai_helper import chat_with_ai


QUICK_PROMPTS = [
    "What should I work on first right now?",
    "Help me plan my day",
    "Which tasks are most at risk of being missed?",
    "Give me a productivity boost tip",
    "How do I avoid procrastinating on my top task?",
    "Summarize my workload for the week",
]


def show():
    st.markdown("# 🤖 AI Co-pilot")
    st.markdown("<p style='color:#8899AA;margin-top:-12px'>Your intelligent productivity partner — powered by Google Gemini</p>",
                unsafe_allow_html=True)

    tasks = get_tasks_sorted_by_urgency()

    # Init session state
    if "messages" not in st.session_state:
        history = get_chat_history(limit=40)
        st.session_state.messages = history if history else []

    col_chat, col_sidebar = st.columns([3, 1])

    with col_sidebar:
        st.markdown("#### ⚡ Quick asks")
        for qp in QUICK_PROMPTS:
            if st.button(qp, key=f"qp_{qp[:20]}", use_container_width=True):
                _send_message(qp, tasks)
                st.rerun()

        st.markdown("---")
        st.markdown("#### 📋 Context")
        pending = [t for t in tasks if t["status"] == "pending"]
        st.markdown(f"""
        <div style="background:#112233;border:1px solid #1e3248;border-radius:10px;padding:12px;font-size:13px">
            <div style="color:#8899AA;margin-bottom:6px">AI can see:</div>
            <div style="color:#F0F4F8">📋 {len(pending)} pending tasks</div>
            <div style="color:#F0F4F8">✅ {len(tasks)-len(pending)} completed</div>
            <div style="color:#F5A623;margin-top:6px">🔴 Top: {pending[0]['title'][:28]+'...' if pending else 'None'}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("")
        if st.button("🗑️ Clear chat history", use_container_width=True):
            st.session_state.messages = []
            clear_chat_history()
            st.rerun()

    with col_chat:
        # Chat display
        chat_container = st.container(height=460)
        with chat_container:
            if not st.session_state.messages:
                st.markdown("""
                <div style="text-align:center;padding:60px 20px;color:#8899AA">
                    <div style="font-size:48px;margin-bottom:12px">🤖</div>
                    <div style="font-size:16px;font-weight:600;color:#F0F4F8;margin-bottom:8px">Your AI co-pilot is ready</div>
                    <div style="font-size:13px">Ask me anything about your tasks, deadlines, or productivity.<br>I can see all your tasks in real time.</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                for msg in st.session_state.messages:
                    if msg["role"] == "user":
                        st.markdown(f"""
                        <div style="display:flex;justify-content:flex-end;margin:4px 0">
                            <div class="ai-chat-msg-user">{msg['content']}</div>
                        </div>""", unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div style="display:flex;justify-content:flex-start;margin:4px 0">
                            <div class="ai-chat-msg-ai">{msg['content'].replace(chr(10),'<br>')}</div>
                        </div>""", unsafe_allow_html=True)

        # Input
        user_input = st.chat_input("Ask your co-pilot anything...", key="copilot_input")
        if user_input:
            _send_message(user_input, tasks)
            st.rerun()


def _send_message(text: str, tasks: list):
    st.session_state.messages.append({"role": "user", "content": text})
    save_chat_message("user", text)

    # Build history for AI (exclude current message)
    history = st.session_state.messages[:-1]

    with st.spinner("🤖 Thinking..."):
        response = chat_with_ai(text, tasks, history)

    st.session_state.messages.append({"role": "assistant", "content": response})
    save_chat_message("assistant", response)
