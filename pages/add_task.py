import streamlit as st
from datetime import date, timedelta
from database.db import add_task
from database.ai_helper import generate_task_plan


def show():
    st.markdown("# ➕ Add New Task")
    st.markdown("<p style='color:#8899AA;margin-top:-12px'>Capture a commitment before it slips away</p>",
                unsafe_allow_html=True)

    with st.form("add_task_form", clear_on_submit=True):
        st.markdown("### Task details")

        title = st.text_input(
            "Task name *",
            placeholder="e.g. Submit project proposal to client"
        )
        description = st.text_area(
            "Description / notes",
            placeholder="Add any extra context, links, or details...",
            height=100
        )

        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox(
                "Category",
                ["work", "study", "personal", "finance", "health"],
                format_func=lambda x: {
                    "work": "💼 Work",
                    "study": "📚 Study",
                    "personal": "🏠 Personal",
                    "finance": "💰 Finance",
                    "health": "❤️ Health",
                }[x]
            )
        with col2:
            priority = st.selectbox(
                "Priority",
                ["high", "medium", "low"],
                format_func=lambda x: {
                    "high": "🔴 High",
                    "medium": "🟠 Medium",
                    "low": "🟢 Low"
                }[x]
            )

        due_date = st.date_input(
            "Due date *",
            value=date.today() + timedelta(days=1),
            min_value=date.today()
        )

        gen_plan = st.checkbox("🤖 Generate AI action plan after saving", value=True)

        col_sub, col_cancel = st.columns([2, 1])
        with col_sub:
            submitted = st.form_submit_button("⚡ Save Task", use_container_width=True)

    if submitted:
        if not title.strip():
            st.error("Please enter a task name.")
            return

        add_task(
            title=title.strip(),
            description=description.strip(),
            category=category,
            priority=priority,
            due_date=due_date.isoformat()
        )

        st.success(f"✅ Task **'{title}'** saved successfully!")

        if gen_plan:
            from database.db import get_tasks_sorted_by_urgency, save_ai_plan, get_all_tasks
            all_tasks = get_all_tasks()
            new_task = next((t for t in reversed(all_tasks) if t["title"] == title.strip()), None)
            if new_task:
                with st.spinner("🤖 Generating your action plan..."):
                    plan = generate_task_plan(new_task)
                    save_ai_plan(new_task["id"], plan)
                st.markdown("### 🤖 Your AI Action Plan")
                st.markdown(f"""
                <div style="background:#112233;border:1px solid #1e3248;border-left:4px solid #F5A623;
                            border-radius:12px;padding:16px 20px;color:#C8D8E8;font-size:14px;line-height:1.8">
                    {plan.replace(chr(10), '<br>')}
                </div>
                """, unsafe_allow_html=True)

        st.markdown("---")
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("➕ Add Another Task"):
                st.rerun()
        with col_b:
            if st.button("📋 View All Tasks"):
                st.session_state["_nav"] = "tasks"
                st.rerun()

    # Tips panel
    st.markdown("---")
    st.markdown("### 💡 Tips for effective task capture")
    st.markdown("""
    <div style="background:#112233;border:1px solid #1e3248;border-radius:12px;padding:16px 20px">
        <ul style="color:#C8D8E8;font-size:13px;line-height:2;margin:0;padding-left:16px">
            <li>Use <b style="color:#F5A623">specific action verbs</b> — "Submit", "Call", "Review" beats "Project stuff"</li>
            <li>Set due dates <b style="color:#F5A623">one day early</b> to build in buffer time</li>
            <li>Break large tasks into <b style="color:#F5A623">sub-tasks</b> using the description field</li>
            <li>Mark anything truly urgent as <b style="color:#E24B4A">High priority</b> — reserve it for real deadlines</li>
            <li>Use the <b style="color:#378ADD">AI plan</b> feature for complex or unfamiliar tasks</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
