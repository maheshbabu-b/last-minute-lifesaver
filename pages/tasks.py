import streamlit as st
from datetime import date
from database.db import (
    get_tasks_sorted_by_urgency, update_task_status, delete_task,
    urgency_css_class, urgency_badge_class, save_ai_plan, get_task_by_id,
    get_habits, add_habit
)
from database.ai_helper import generate_task_plan


def show():
    st.markdown("# ✅ My Tasks")
    st.markdown("<p style='color:#8899AA;margin-top:-12px'>Manage and track all your commitments</p>",
                unsafe_allow_html=True)

    # Filter bar
    col_f1, col_f2, col_f3 = st.columns([2, 2, 3])
    with col_f1:
        status_filter = st.selectbox("Status", ["All", "Pending", "Done"], key="task_status_filter")
    with col_f2:
        cat_filter = st.selectbox("Category", ["All", "work", "study", "personal", "finance", "health"])
    with col_f3:
        search = st.text_input("🔍 Search tasks", placeholder="Search by title...", label_visibility="collapsed")

    sf = None if status_filter == "All" else status_filter.lower()
    tasks = get_tasks_sorted_by_urgency(status_filter=sf)

    if cat_filter != "All":
        tasks = [t for t in tasks if t["category"] == cat_filter]
    if search:
        tasks = [t for t in tasks if search.lower() in t["title"].lower()]

    st.markdown(f"<p style='color:#8899AA;font-size:13px'>{len(tasks)} task(s) found</p>",
                unsafe_allow_html=True)

    if not tasks:
        st.info("No tasks found. Add one using the ➕ Add Task page!")
        return

    for t in tasks:
        _render_full_task(t)

    st.markdown("---")
    st.markdown("### 🔁 Habit Tracker")
    habits = get_habits()
    if habits:
        for h in habits:
            c1, c2, c3 = st.columns([3, 1, 1])
            with c1:
                st.markdown(f"""
                <div style="background:#112233;border:1px solid #1e3248;border-radius:8px;padding:10px 14px;
                            display:flex;align-items:center;gap:10px">
                    <span style="font-size:18px">🔥</span>
                    <div>
                        <div style="color:#F0F4F8;font-weight:600;font-size:14px">{h['name']}</div>
                        <div style="color:#8899AA;font-size:12px">{h['frequency']} · {h['streak']} day streak</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                st.markdown(f"<div style='padding-top:8px'></div>", unsafe_allow_html=True)
                from database.db import mark_habit_done
                if st.button("✅ Done", key=f"hd_{h['id']}"):
                    mark_habit_done(h["id"])
                    st.rerun()

    st.markdown("**Add new habit:**")
    c1, c2, c3 = st.columns([3, 2, 1])
    with c1:
        new_habit = st.text_input("Habit name", key="new_habit_name", label_visibility="collapsed",
                                   placeholder="e.g. Morning run")
    with c2:
        freq = st.selectbox("Frequency", ["daily", "weekly"], key="new_habit_freq", label_visibility="collapsed")
    with c3:
        if st.button("Add habit"):
            if new_habit.strip():
                add_habit(new_habit.strip(), freq)
                st.rerun()


def _render_full_task(t):
    urg = t["urgency"]
    css = urgency_css_class(urg)
    badge = urgency_badge_class(urg)
    today = date.today()

    try:
        due_d = date.fromisoformat(t["due_date"])
        diff = (due_d - today).days
        if diff < 0:   due_str = f"⚠️ {abs(diff)}d overdue"
        elif diff == 0: due_str = "🚨 Due today"
        elif diff == 1: due_str = "⏰ Due tomorrow"
        else:           due_str = f"📅 Due in {diff}d"
    except Exception:
        due_str = t["due_date"]

    tag_cls = f"tag-{t['category']}"

    with st.container():
        col1, col2, col3, col4 = st.columns([5, 1, 1, 1])
        with col1:
            st.markdown(f"""
            <div class="task-card {css}">
                <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:6px">
                    <span style="color:#F0F4F8;font-weight:600;font-size:15px;
                                 {'text-decoration:line-through;opacity:0.6' if t['status']=='done' else ''}">{t['title']}</span>
                    <span class="urgency-badge {badge}">{t['urgency_label']}</span>
                    <span class="{tag_cls}">{t['category']}</span>
                </div>
                <div style="display:flex;gap:16px;font-size:12px;color:#8899AA;flex-wrap:wrap">
                    <span>{due_str}</span>
                    <span>Priority: <b style="color:#F0F4F8">{t['priority']}</b></span>
                    <span>Urgency: <b style="color:#F5A623">{int(urg*100)}%</b></span>
                </div>
                {f'<div style="color:#8899AA;font-size:12px;margin-top:6px">{t["description"]}</div>' if t.get("description") else ''}
                {f'<div style="background:#0a1520;border-radius:6px;padding:8px;margin-top:8px;color:#C8D8E8;font-size:12px;line-height:1.5">{t["ai_plan"].replace(chr(10),"<br>")}</div>' if t.get("ai_plan") else ''}
            </div>
            """, unsafe_allow_html=True)

        with col2:
            if t["status"] == "pending":
                if st.button("✅", key=f"done_{t['id']}", help="Mark done"):
                    update_task_status(t["id"], "done")
                    st.rerun()
            else:
                if st.button("↩️", key=f"undo_{t['id']}", help="Mark pending"):
                    update_task_status(t["id"], "pending")
                    st.rerun()

        with col3:
            if st.button("🤖", key=f"ai_{t['id']}", help="Get AI plan"):
                with st.spinner("Generating plan..."):
                    plan = generate_task_plan(t)
                    save_ai_plan(t["id"], plan)
                    st.rerun()

        with col4:
            if st.button("🗑️", key=f"del_{t['id']}", help="Delete"):
                delete_task(t["id"])
                st.rerun()
