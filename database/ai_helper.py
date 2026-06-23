import os
import streamlit as st
from datetime import date
import google.generativeai as genai


def get_gemini_client():
    api_key = os.environ.get("GOOGLE_API_KEY") or st.secrets.get("GOOGLE_API_KEY", "")
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-1.5-flash")


def build_system_context(tasks):
    today = date.today().isoformat()
    pending = [t for t in tasks if t["status"] == "pending"]
    task_lines = "\n".join(
        f'- "{t["title"]}" ({t["category"]}, {t["priority"]} priority, due {t["due_date"]}, urgency {int(t.get("urgency",0)*100)}%)'
        for t in pending[:15]
    )
    done_count = sum(1 for t in tasks if t["status"] == "done")
    return f"""You are LifeSaver AI — a sharp, empathetic productivity co-pilot. Today is {today}.

User's pending tasks:
{task_lines or "No pending tasks."}

Completed: {done_count} of {len(tasks)} total tasks.

Your job: help users prioritize, plan and complete tasks before deadlines. Be concise and action-focused.
Rules:
- Keep responses under 150 words unless explicitly asked for more
- Lead with the most important insight
- Use short bullet points when listing steps
- Be encouraging but realistic
- Never use markdown headers (##, ###)
- Reference their actual task names when relevant
"""


def chat_with_ai(user_message: str, tasks: list, history: list) -> str:
    model = get_gemini_client()
    if model is None:
        return (
            "⚠️ **API key not configured.** "
            "Add your `GOOGLE_API_KEY` to `.streamlit/secrets.toml` or set it as an environment variable. "
            "Get a free key at [aistudio.google.com](https://aistudio.google.com/apikey)."
        )

    system_ctx = build_system_context(tasks)
    
    # Build conversation for Gemini
    gemini_history = []
    for msg in history[-20:]:  # last 20 messages
        role = "user" if msg["role"] == "user" else "model"
        gemini_history.append({"role": role, "parts": [msg["content"]]})

    try:
        chat = model.start_chat(history=gemini_history)
        full_prompt = f"{system_ctx}\n\nUser: {user_message}"
        response = chat.send_message(full_prompt)
        return response.text
    except Exception as e:
        err = str(e)
        if "API_KEY" in err.upper() or "invalid" in err.lower():
            return "⚠️ Invalid API key. Please check your `GOOGLE_API_KEY` in `.streamlit/secrets.toml`."
        if "quota" in err.lower():
            return "⚠️ API quota exceeded. Please check your Google AI Studio usage limits."
        return f"⚠️ AI error: {err}"


def generate_task_plan(task: dict) -> str:
    model = get_gemini_client()
    if model is None:
        return "Configure your GOOGLE_API_KEY to get AI-generated plans."

    today = date.today().isoformat()
    due = task.get("due_date", "soon")
    from datetime import date as d_
    try:
        days_left = (d_.fromisoformat(due) - d_.today()).days
    except Exception:
        days_left = 3

    prompt = f"""Create a concise action plan for this task:

Task: {task['title']}
Details: {task.get('description', 'None')}
Category: {task['category']}
Priority: {task['priority']}
Due: {due} ({days_left} days from today: {today})

Format: 
- 3-5 specific, numbered action steps
- One "pro tip" at the end
- Keep it under 120 words total
- Be very practical and specific
"""

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Could not generate plan: {str(e)}"


def get_daily_briefing(tasks: list) -> str:
    model = get_gemini_client()
    if model is None:
        return "Configure your GOOGLE_API_KEY to get AI briefings."

    system_ctx = build_system_context(tasks)
    prompt = f"""{system_ctx}

Generate a sharp morning briefing (under 100 words):
1. Most urgent task to tackle first and why
2. One productivity tip specific to today's task load
3. Motivational closing line

No headers, just 3 short paragraphs."""

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Could not generate briefing: {str(e)}"


def prioritize_tasks_ai(tasks: list) -> str:
    model = get_gemini_client()
    if model is None:
        return "Configure your GOOGLE_API_KEY for AI prioritization."

    system_ctx = build_system_context(tasks)
    prompt = f"""{system_ctx}

Rank the top 3 pending tasks in order of what to do TODAY. For each:
- Task name
- One sentence why it's urgent
Keep total response under 80 words."""

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Could not prioritize: {str(e)}"
