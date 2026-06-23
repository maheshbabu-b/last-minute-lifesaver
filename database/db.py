import sqlite3
import os
from datetime import datetime, date, timedelta
import json

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "lifesaver.db")

def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            description TEXT DEFAULT '',
            category    TEXT DEFAULT 'work',
            priority    TEXT DEFAULT 'medium',
            due_date    TEXT NOT NULL,
            status      TEXT DEFAULT 'pending',
            created_at  TEXT DEFAULT (datetime('now')),
            updated_at  TEXT DEFAULT (datetime('now')),
            ai_plan     TEXT DEFAULT ''
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS habits (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            frequency   TEXT DEFAULT 'daily',
            streak      INTEGER DEFAULT 0,
            last_done   TEXT DEFAULT '',
            created_at  TEXT DEFAULT (datetime('now'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            role        TEXT NOT NULL,
            content     TEXT NOT NULL,
            created_at  TEXT DEFAULT (datetime('now'))
        )
    """)

    # Seed sample tasks if empty
    c.execute("SELECT COUNT(*) FROM tasks")
    if c.fetchone()[0] == 0:
        today = date.today()
        samples = [
            ("Submit quarterly report", "Include Q4 metrics and KPI summary", "work", "high",
             (today + timedelta(days=1)).isoformat(), "pending"),
            ("Pay credit card bill", "Check auto-pay is set up", "finance", "high",
             (today + timedelta(days=2)).isoformat(), "pending"),
            ("Study for ML exam", "Cover chapters 5-9, focus on neural nets", "study", "medium",
             (today + timedelta(days=4)).isoformat(), "pending"),
            ("Doctor appointment prep", "List all symptoms and questions", "health", "medium",
             (today + timedelta(days=6)).isoformat(), "pending"),
            ("Reply to client emails", "3 pending threads need responses", "work", "high",
             today.isoformat(), "pending"),
            ("Buy groceries", "Weekly shopping list", "personal", "low",
             (today - timedelta(days=1)).isoformat(), "done"),
        ]
        c.executemany(
            "INSERT INTO tasks (title,description,category,priority,due_date,status) VALUES (?,?,?,?,?,?)",
            samples
        )

        # Seed habits
        habits = [
            ("Morning workout", "daily", 5),
            ("Read 20 pages", "daily", 12),
            ("Weekly review", "weekly", 3),
        ]
        for name, freq, streak in habits:
            c.execute(
                "INSERT INTO habits (name, frequency, streak) VALUES (?,?,?)",
                (name, freq, streak)
            )

    conn.commit()
    conn.close()

# ─── Task CRUD ────────────────────────────────────────────────

def get_all_tasks(filter_status=None):
    conn = get_conn()
    c = conn.cursor()
    if filter_status:
        c.execute("SELECT * FROM tasks WHERE status=? ORDER BY due_date ASC", (filter_status,))
    else:
        c.execute("SELECT * FROM tasks ORDER BY due_date ASC")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def add_task(title, description, category, priority, due_date):
    conn = get_conn()
    conn.execute(
        "INSERT INTO tasks (title,description,category,priority,due_date) VALUES (?,?,?,?,?)",
        (title, description, category, priority, due_date)
    )
    conn.commit()
    conn.close()

def update_task_status(task_id, status):
    conn = get_conn()
    conn.execute(
        "UPDATE tasks SET status=?, updated_at=datetime('now') WHERE id=?",
        (status, task_id)
    )
    conn.commit()
    conn.close()

def delete_task(task_id):
    conn = get_conn()
    conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    conn.commit()
    conn.close()

def save_ai_plan(task_id, plan):
    conn = get_conn()
    conn.execute("UPDATE tasks SET ai_plan=? WHERE id=?", (plan, task_id))
    conn.commit()
    conn.close()

def get_task_by_id(task_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    conn.close()
    return dict(row) if row else None

# ─── Urgency Scoring ──────────────────────────────────────────

def compute_urgency(task):
    if task["status"] == "done":
        return 0.0
    today = date.today()
    try:
        due = date.fromisoformat(task["due_date"])
    except Exception:
        return 0.1
    days = (due - today).days
    p = {"high": 1.0, "medium": 0.7, "low": 0.4}.get(task["priority"], 0.5)
    if days < 0:   base = 1.0
    elif days == 0: base = 0.95
    elif days <= 2: base = 0.70
    elif days <= 5: base = 0.40
    elif days <= 10:base = 0.20
    else:           base = 0.08
    return round(min(base * p + 0.05 * (1 - p), 1.0), 3)

def urgency_label(score):
    if score >= 0.80: return "🔴 Critical"
    if score >= 0.55: return "🟠 High"
    if score >= 0.30: return "🔵 Medium"
    return "🟢 Low"

def urgency_css_class(score):
    if score >= 0.80: return "urgent"
    if score >= 0.55: return "warning"
    if score >= 0.30: return "normal"
    return "low"

def urgency_badge_class(score):
    if score >= 0.80: return "badge-critical"
    if score >= 0.55: return "badge-high"
    if score >= 0.30: return "badge-medium"
    return "badge-low"

def get_tasks_sorted_by_urgency(status_filter=None):
    tasks = get_all_tasks(filter_status=status_filter)
    for t in tasks:
        t["urgency"] = compute_urgency(t)
        t["urgency_label"] = urgency_label(t["urgency"])
    return sorted(tasks, key=lambda x: x["urgency"], reverse=True)

def get_productivity_score():
    tasks = get_all_tasks()
    if not tasks:
        return 72
    total = len(tasks)
    done = sum(1 for t in tasks if t["status"] == "done")
    today = date.today()
    overdue = sum(1 for t in tasks if t["status"] == "pending"
                  and date.fromisoformat(t["due_date"]) < today)
    completion = (done / total) * 50
    on_track = max(0, (1 - overdue / max(total, 1))) * 50
    return min(100, int(completion + on_track))

# ─── Habits ──────────────────────────────────────────────────

def get_habits():
    conn = get_conn()
    rows = [dict(r) for r in conn.execute("SELECT * FROM habits").fetchall()]
    conn.close()
    return rows

def mark_habit_done(habit_id):
    today_str = date.today().isoformat()
    conn = get_conn()
    row = dict(conn.execute("SELECT * FROM habits WHERE id=?", (habit_id,)).fetchone())
    new_streak = row["streak"] + 1 if row["last_done"] != today_str else row["streak"]
    conn.execute("UPDATE habits SET streak=?, last_done=? WHERE id=?",
                 (new_streak, today_str, habit_id))
    conn.commit()
    conn.close()

def add_habit(name, frequency):
    conn = get_conn()
    conn.execute("INSERT INTO habits (name, frequency) VALUES (?,?)", (name, frequency))
    conn.commit()
    conn.close()

# ─── Chat History ─────────────────────────────────────────────

def save_chat_message(role, content):
    conn = get_conn()
    conn.execute("INSERT INTO chat_history (role, content) VALUES (?,?)", (role, content))
    conn.commit()
    conn.close()

def get_chat_history(limit=50):
    conn = get_conn()
    rows = conn.execute(
        "SELECT role, content FROM chat_history ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in reversed(rows)]

def clear_chat_history():
    conn = get_conn()
    conn.execute("DELETE FROM chat_history")
    conn.commit()
    conn.close()
