# ⚡ LifeSaver AI — Deadline Intelligence

An AI-powered productivity companion that helps students, professionals, and entrepreneurs beat deadlines using **Google Gemini AI** + **Streamlit**.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🔴 Urgency Scoring | Every task gets a live urgency % based on deadline + priority |
| 🤖 AI Co-pilot | Chat with Gemini — it sees your tasks and gives context-aware advice |
| 📋 AI Action Plans | One click generates a step-by-step plan for any task |
| 📊 Analytics | Visual dashboards: urgency distribution, timeline, category breakdown |
| 🔁 Habit Tracker | Daily/weekly habits with streak tracking |
| ☀️ AI Morning Briefing | Auto-generated daily briefing with top priorities |

---

## 🛠️ Local Setup

### 1. Clone / download the project
```bash
cd lifesaver-ai
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get your free Gemini API key
1. Go to **https://aistudio.google.com/apikey**
2. Sign in with your Google account
3. Click **"Create API key"**
4. Copy the key

### 4. Add your API key
Open `.streamlit/secrets.toml` and replace the placeholder:
```toml
GOOGLE_API_KEY = "AIza...your-key-here"
```

### 5. Run the app
```bash
streamlit run app.py
```

Visit **http://localhost:8501** 🎉

---

## ☁️ Deploy on Streamlit Community Cloud (Free)

Streamlit Community Cloud is the easiest way to deploy — it's **free** and works in minutes.

### Step 1 — Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/lifesaver-ai.git
git push -u origin main
```

### Step 2 — Deploy on Streamlit Cloud
1. Go to **https://share.streamlit.io**
2. Sign in with GitHub
3. Click **"New app"**
4. Select your repo → branch `main` → main file `app.py`
5. Click **"Advanced settings"** → **Secrets** tab
6. Paste:
   ```toml
   GOOGLE_API_KEY = "AIza...your-key-here"
   ```
7. Click **"Deploy!"**

Your app will be live at `https://YOUR_APP.streamlit.app` in ~2 minutes.

---

## 🔑 Environment Variable (Alternative)

Instead of secrets.toml, you can set an env var:
```bash
export GOOGLE_API_KEY="AIza...your-key-here"
streamlit run app.py
```

---

## 📁 Project Structure

```
lifesaver-ai/
├── app.py                    # Entry point, navigation, global CSS
├── requirements.txt          # Python dependencies
├── .streamlit/
│   ├── config.toml           # Theme + server config
│   └── secrets.toml          # API key (never commit this!)
├── database/
│   ├── db.py                 # SQLite CRUD + urgency scoring
│   └── ai_helper.py          # Google Gemini AI integration
├── pages/
│   ├── dashboard.py          # Overview + AI briefing + habits
│   ├── tasks.py              # Full task list + management
│   ├── add_task.py           # New task form + AI plan
│   ├── ai_copilot.py         # Full AI chat interface
│   └── analytics.py          # Charts and insights
└── data/
    └── lifesaver.db          # SQLite database (auto-created)
```

---

## 🧠 Urgency Score Formula

```
urgency = base_score(days_until_due) × priority_multiplier

Priority multipliers: high=1.0, medium=0.7, low=0.4
Base scores: overdue=1.0, today=0.95, 1-2d=0.70, 3-5d=0.40, 6-10d=0.20, 10+d=0.08
```

---

## 🔒 Security Notes

- **Never commit** `.streamlit/secrets.toml` to git (add to `.gitignore`)
- The SQLite database stores data locally; no external DB needed
- Gemini API key is only used server-side, never exposed to the browser

---

## 📦 Tech Stack

- **Frontend/Backend**: Streamlit 1.32+
- **AI**: Google Gemini 1.5 Flash (via `google-generativeai`)
- **Database**: SQLite (via Python `sqlite3`)
- **Charts**: Plotly Express
- **Data**: Pandas
