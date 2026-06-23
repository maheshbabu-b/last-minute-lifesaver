import streamlit as st
from datetime import date, timedelta
from database.db import (
    get_tasks_sorted_by_urgency, update_task_status, delete_task,
    urgency_css_class, urgency_badge_class, get_habits, mark_habit_done
)
from database.ai_helper import get_daily_briefing, prioritize_tasks_ai


def show():
    st.markdown("# 🏠 Dashboard")
    st.markdown("<p style='color:#8899AA;margin-top:-12px'>Your mission control center</p>", unsafe_allow_html=True)

    tasks = get_tasks_sorted_by_urgency()
    pending = [t for t in tasks if t["status"] == "pending"]
    done    = [t for t in tasks if t["status"] == "done"]
    today   = date.today()
    due_today = [t for t in pending if date.fromisoformat(t["due_date"]) == today]
    overdue   = [t for t in pending if date.fromisoformat(t["due_date"]) < today]

    # ── KPI metrics ────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("📋 Total Tasks", len(tasks))
    with c2:
        st.metric("🔴 Due Today", len(due_today), delta=None)
    with c3:
        st.metric("⚠️ Overdue", len(overdue))
    with c4:
        pct = int(len(done) / max(len(tasks), 1) * 100)
        st.metric("✅ Completed", f"{pct}%", delta=f"{len(done)} tasks")

    st.markdown("---")

    # ── AI Briefing ────────────────────────────────────────────
    col_brief, col_pri = st.columns([3, 2])

    with col_brief:
        st.markdown("### 🤖 AI Morning Briefing")
        if st.button("🔄 Refresh Briefing", key="briefing_btn"):
            with st.spinner("Generating briefing..."):
                briefing = get_daily_briefing(tasks)
                st.session_state["briefing"] = briefing

        briefing_text = st.session_state.get("briefing", None)
        if briefing_text is None:
            with st.spinner("Loading briefing..."):
                briefing_text = get_daily_briefing(tasks)
                st.session_state["briefing"] = briefing_text

        st.markdown(f"""
        <div style="background:#112233;border:1px solid #1e3248;border-left:4px solid #F5A623;
                    border-radius:12px;padding:16px 20px;color:#C8D8E8;font-size:14px;line-height:1.7">
            {briefing_text.replace(chr(10), '<br>')}
        </div>
        """, unsafe_allow_html=True)

    with col_pri:
        st.markdown("### 🎯 AI Priority Order")
        if st.button("🔄 Re-prioritize", key="pri_btn"):
            with st.spinner("Analyzing tasks..."):
                pri = prioritize_tasks_ai(tasks)
                st.session_state["priority_ai"] = pri

        pri_text = st.session_state.get("priority_ai", None)
        if pri_text is None:
            with st.spinner("..."):
                pri_text = prioritize_tasks_ai(tasks)
                st.session_state["priority_ai"] = pri_text

        st.markdown(f"""
        <div style="background:#112233;border:1px solid #1e3248;border-left:4px solid #378ADD;
                    border-radius:12px;padding:16px 20px;color:#C8D8E8;font-size:14px;line-height:1.7">
            {pri_text.replace(chr(10), '<br>')}
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Urgent Tasks ────────────────────────────────────────────
    st.markdown("### ⚡ Urgent Tasks")
    urgent_tasks = [t for t in tasks if t["status"] == "pending" and t["urgency"] >= 0.5]

    if not urgent_tasks:
        st.success("🎉 No urgent tasks right now! Great job staying on top of things.")
    else:
        for t in urgent_tasks[:5]:
            _render_task_card(t, compact=True)

    st.markdown("---")

    # ── Habits ──────────────────────────────────────────────────
    st.markdown("### 🔁 Today's Habits")
    habits = get_habits()
    today_str = date.today().isoformat()

    if not habits:
        st.info("No habits tracked yet. Add some in the Tasks page!")
    else:
        cols = st.columns(min(len(habits), 3))
        for i, h in enumerate(habits[:3]):
            done_today = h.get("last_done") == today_str
            with cols[i]:
                st.markdown(f"""
                <div style="background:#112233;border:1px solid {'#1D9E75' if done_today else '#1e3248'};
                            border-radius:12px;padding:14px;text-align:center">
                    <div style="font-size:24px">{'✅' if done_today else '⭕'}</div>
                    <div style="color:#F0F4F8;font-weight:600;font-size:14px;margin:6px 0 2px">{h['name']}</div>
                    <div style="color:#F5A623;font-size:13px">🔥 {h['streak']} day streak</div>
                </div>
                """, unsafe_allow_html=True)
                if not done_today:
                    if st.button(f"Mark done", key=f"habit_{h['id']}"):
                        mark_habit_done(h["id"])
                        st.rerun()


def _render_task_card(t, compact=False):
    urg = t["urgency"]
    css = urgency_css_class(urg)
    badge = urgency_badge_class(urg)
    today = date.today()
    try:
        due_d = date.fromisoformat(t["due_date"])
        diff = (due_d - today).days
        if diff < 0:
            due_str = f"⚠️ {abs(diff)}d overdue"
        elif diff == 0:
            due_str = "🚨 Due today"
        elif diff == 1:
            due_str = "⏰ Due tomorrow"
        else:
            due_str = f"📅 Due in {diff}d"
    except Exception:
        due_str = t["due_date"]

    tag_cls = f"tag-{t['category']}"

    col1, col2 = st.columns([5, 1])
    with col1:
        st.markdown(f"""
        <div class="task-card {css}">
            <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:6px">
                <span style="color:#F0F4F8;font-weight:600;font-size:15px">{t['title']}</span>
                <span class="urgency-badge {badge}">{t['urgency_label']}</span>
                <span class="{tag_cls}">{t['category']}</span>
            </div>
            <div style="display:flex;gap:16px;font-size:12px;color:#8899AA">
                <span>{due_str}</span>
                <span>Priority: <b style="color:#F0F4F8">{t['priority']}</b></span>
                <span>Urgency: <b style="color:#F5A623">{int(urg*100)}%</b></span>
            </div>
            {f'<div style="color:#8899AA;font-size:12px;margin-top:4px">{t["description"]}</div>' if t.get("description") and not compact else ''}
        </div>
        """, unsafe_allow_html=True)
    with col2:
        if t["status"] == "pending":
            if st.button("✅ Done", key=f"done_dash_{t['id']}"):
                update_task_status(t["id"], "done")
                st.rerun()
