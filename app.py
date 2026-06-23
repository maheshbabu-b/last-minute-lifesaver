import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from database.db import init_db
st.set_page_config(
    page_title="LifeSaver AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject global CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
h1, h2, h3, .brand-font {
    font-family: 'Space Grotesk', sans-serif !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0D1B2A !important;
    min-width: 220px !important;
}
[data-testid="stSidebar"] * {
    color: #8899AA !important;
}
[data-testid="stSidebar"] h1 {
    color: #F0F4F8 !important;
    font-size: 1.4rem !important;
}

/* Metric cards */
[data-testid="metric-container"] {
    background: #1a2a3a;
    border: 1px solid #1e3248;
    border-radius: 12px;
    padding: 16px;
}
[data-testid="stMetricValue"] {
    color: #F0F4F8 !important;
    font-family: 'Space Grotesk', sans-serif !important;
}

/* Main background */
.main .block-container {
    background: #0a1520;
    padding-top: 1.5rem;
}

/* Buttons */
.stButton > button {
    background: #F5A623 !important;
    color: #0D1B2A !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    background: #e09510 !important;
    transform: translateY(-1px) !important;
}

/* Task cards */
.task-card {
    background: #112233;
    border: 1px solid #1e3248;
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 10px;
    transition: border-color 0.2s;
}
.task-card:hover {
    border-color: #F5A623;
}
.task-card.urgent {
    border-left: 4px solid #E24B4A;
}
.task-card.warning {
    border-left: 4px solid #EF9F27;
}
.task-card.normal {
    border-left: 4px solid #378ADD;
}
.task-card.low {
    border-left: 4px solid #1D9E75;
}

.urgency-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 99px;
    font-size: 11px;
    font-weight: 600;
}
.badge-critical { background: #2d0a0a; color: #E24B4A; }
.badge-high     { background: #2d1a00; color: #EF9F27; }
.badge-medium   { background: #0a1e35; color: #378ADD; }
.badge-low      { background: #0a2018; color: #1D9E75; }

.tag-work     { background: #0a1e35; color: #85B7EB; padding: 2px 8px; border-radius: 99px; font-size: 10px; }
.tag-study    { background: #1a1040; color: #AFA9EC; padding: 2px 8px; border-radius: 99px; font-size: 10px; }
.tag-personal { background: #0a2018; color: #5DCAA5; padding: 2px 8px; border-radius: 99px; font-size: 10px; }
.tag-finance  { background: #2d1a00; color: #FAC775; padding: 2px 8px; border-radius: 99px; font-size: 10px; }
.tag-health   { background: #2d0a1a; color: #ED93B1; padding: 2px 8px; border-radius: 99px; font-size: 10px; }

.progress-bar-outer {
    background: #1e3248;
    border-radius: 4px;
    height: 8px;
    width: 100%;
}
.progress-bar-inner {
    height: 8px;
    border-radius: 4px;
    background: linear-gradient(90deg, #1D9E75, #F5A623);
    transition: width 0.5s ease;
}

.ai-chat-msg-user {
    background: #F5A623;
    color: #0D1B2A;
    padding: 10px 14px;
    border-radius: 12px 12px 4px 12px;
    margin: 6px 0;
    font-size: 14px;
    max-width: 85%;
    margin-left: auto;
}
.ai-chat-msg-ai {
    background: #112233;
    border: 1px solid #1e3248;
    color: #C8D8E8;
    padding: 10px 14px;
    border-radius: 12px 12px 12px 4px;
    margin: 6px 0;
    font-size: 14px;
    max-width: 85%;
}
.section-header {
    color: #8899AA;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin: 16px 0 8px 0;
    font-family: 'Space Grotesk', sans-serif;
}

/* Input fields */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div > div {
    background: #112233 !important;
    border: 1px solid #1e3248 !important;
    color: #F0F4F8 !important;
    border-radius: 8px !important;
}

/* Chat input */
.stChatInput {
    background: #112233 !important;
    border: 1px solid #1e3248 !important;
}
</style>
""", unsafe_allow_html=True)

# Init DB
init_db()

# Sidebar navigation
with st.sidebar:
    st.markdown("## ⚡ LifeSaver AI")
    st.markdown("*Deadline intelligence*")
    st.markdown("---")

    page = st.radio(
        "Navigate",
        ["🏠 Dashboard", "✅ My Tasks", "➕ Add Task", "🤖 AI Co-pilot", "📊 Analytics"],
        label_visibility="collapsed"
    )
    st.markdown("---")

    # Productivity score
    from database.db import get_productivity_score
    score = get_productivity_score()
    st.markdown("**Productivity Score**")
    st.markdown(f"""
    <div class="progress-bar-outer">
        <div class="progress-bar-inner" style="width:{score}%"></div>
    </div>
    <p style="color:#F5A623; font-family:'Space Grotesk',sans-serif; font-size:22px; font-weight:700; margin:4px 0 0 0;">{score}<span style="font-size:14px; color:#8899AA">/100</span></p>
    """, unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("<small style='color:#8899AA'>Powered by Google Gemini</small>", unsafe_allow_html=True)

# Route pages
if "Dashboard" in page:
    from pages.dashboard import show
    show()
elif "My Tasks" in page:
    from pages.tasks import show
    show()
elif "Add Task" in page:
    from pages.add_task import show
    show()
elif "AI Co-pilot" in page:
    from pages.ai_copilot import show
    show()
elif "Analytics" in page:
    from pages.analytics import show
    show()
