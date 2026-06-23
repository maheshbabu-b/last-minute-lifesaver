import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
from database.db import get_all_tasks, compute_urgency


DARK_PLOTLY = dict(
    plot_bgcolor="#0D1B2A",
    paper_bgcolor="#112233",
    font_color="#C8D8E8",
    title_font_color="#F0F4F8",
)

COLOR_MAP = {
    "work": "#378ADD",
    "study": "#AFA9EC",
    "personal": "#5DCAA5",
    "finance": "#FAC775",
    "health": "#ED93B1",
}


def show():
    st.markdown("# 📊 Analytics")
    st.markdown("<p style='color:#8899AA;margin-top:-12px'>Understand your productivity patterns</p>",
                unsafe_allow_html=True)

    tasks = get_all_tasks()
    if not tasks:
        st.info("No tasks yet. Add some tasks to see analytics!")
        return

    df = pd.DataFrame(tasks)
    df["urgency"] = df.apply(lambda r: compute_urgency(dict(r)), axis=1)
    df["due_date"] = pd.to_datetime(df["due_date"])
    df["is_done"] = df["status"] == "done"
    df["is_overdue"] = (~df["is_done"]) & (df["due_date"].dt.date < date.today())

    # ── Top metrics ─────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1: st.metric("Total", len(df))
    with c2: st.metric("Done", int(df["is_done"].sum()))
    with c3: st.metric("Pending", int((df["status"] == "pending").sum()))
    with c4: st.metric("Overdue", int(df["is_overdue"].sum()))
    with c5:
        avg_urg = df[df["status"] == "pending"]["urgency"].mean() if len(df) > 0 else 0
        st.metric("Avg Urgency", f"{int(avg_urg*100)}%")

    st.markdown("---")

    col_a, col_b = st.columns(2)

    # ── Tasks by Category ───────────────────────────────────────
    with col_a:
        cat_counts = df.groupby("category").size().reset_index(name="count")
        fig = px.pie(
            cat_counts, values="count", names="category",
            title="Tasks by Category",
            color="category", color_discrete_map=COLOR_MAP,
            hole=0.45
        )
        fig.update_layout(**DARK_PLOTLY, legend_font_color="#C8D8E8",
                          title_font_size=15, margin=dict(t=40, b=10, l=10, r=10))
        fig.update_traces(textfont_color="#0D1B2A")
        st.plotly_chart(fig, use_container_width=True)

    # ── Status Breakdown ────────────────────────────────────────
    with col_b:
        status_df = df.groupby(["category", "status"]).size().reset_index(name="count")
        fig2 = px.bar(
            status_df, x="category", y="count", color="status",
            title="Status by Category",
            color_discrete_map={"pending": "#F5A623", "done": "#1D9E75"},
            barmode="group"
        )
        fig2.update_layout(**DARK_PLOTLY, title_font_size=15,
                           margin=dict(t=40, b=10, l=10, r=10),
                           legend_font_color="#C8D8E8",
                           xaxis=dict(gridcolor="#1e3248"),
                           yaxis=dict(gridcolor="#1e3248"))
        st.plotly_chart(fig2, use_container_width=True)

    col_c, col_d = st.columns(2)

    # ── Urgency Distribution ────────────────────────────────────
    with col_c:
        pending_df = df[df["status"] == "pending"].copy()
        if not pending_df.empty:
            pending_df["urgency_pct"] = (pending_df["urgency"] * 100).round(0).astype(int)
            pending_df["urg_label"] = pending_df["urgency"].apply(lambda u:
                "Critical (80-100%)" if u >= 0.8 else
                "High (55-79%)" if u >= 0.55 else
                "Medium (30-54%)" if u >= 0.3 else "Low (<30%)"
            )
            urg_counts = pending_df.groupby("urg_label").size().reset_index(name="count")
            color_map_urg = {
                "Critical (80-100%)": "#E24B4A",
                "High (55-79%)": "#EF9F27",
                "Medium (30-54%)": "#378ADD",
                "Low (<30%)": "#1D9E75",
            }
            fig3 = px.bar(
                urg_counts, x="urg_label", y="count",
                title="Urgency Distribution (Pending)",
                color="urg_label", color_discrete_map=color_map_urg
            )
            fig3.update_layout(**DARK_PLOTLY, title_font_size=15,
                               margin=dict(t=40, b=10, l=10, r=10),
                               showlegend=False,
                               xaxis=dict(gridcolor="#1e3248"),
                               yaxis=dict(gridcolor="#1e3248"))
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info("No pending tasks to analyze.")

    # ── Timeline ────────────────────────────────────────────────
    with col_d:
        timeline_df = df[df["status"] == "pending"].copy()
        if not timeline_df.empty:
            timeline_df["days_until"] = (timeline_df["due_date"].dt.date.apply(
                lambda d: (d - date.today()).days
            ))
            timeline_df = timeline_df.sort_values("days_until")
            fig4 = px.scatter(
                timeline_df, x="due_date", y="urgency",
                color="category", size_max=15,
                title="Task Timeline vs Urgency",
                color_discrete_map=COLOR_MAP,
                hover_data=["title", "priority"]
            )
            fig4.update_traces(marker=dict(size=12, opacity=0.85))
            fig4.update_layout(**DARK_PLOTLY, title_font_size=15,
                               margin=dict(t=40, b=10, l=10, r=10),
                               legend_font_color="#C8D8E8",
                               xaxis=dict(gridcolor="#1e3248"),
                               yaxis=dict(gridcolor="#1e3248", range=[0, 1.05]))
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("No pending tasks for timeline.")

    st.markdown("---")

    # ── Priority breakdown ───────────────────────────────────────
    st.markdown("### Priority Breakdown")
    for pri, color in [("high", "#E24B4A"), ("medium", "#EF9F27"), ("low", "#1D9E75")]:
        pri_tasks = df[df["priority"] == pri]
        done = int(pri_tasks["is_done"].sum())
        total = len(pri_tasks)
        pct = int(done / max(total, 1) * 100)
        st.markdown(f"""
        <div style="margin-bottom:10px">
            <div style="display:flex;justify-content:space-between;margin-bottom:4px">
                <span style="color:#F0F4F8;font-weight:600;text-transform:capitalize">{pri} Priority</span>
                <span style="color:#8899AA;font-size:13px">{done}/{total} done · {pct}%</span>
            </div>
            <div class="progress-bar-outer">
                <div style="height:8px;border-radius:4px;background:{color};width:{pct}%;transition:width 0.5s"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
