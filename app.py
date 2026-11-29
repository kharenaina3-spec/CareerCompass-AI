
import os
import json
import sqlite3
import re
from pathlib import Path
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

try:
    from google import genai
except Exception:
    genai = None

try:
    from pypdf import PdfReader
except Exception:
    PdfReader = None

try:
    from docx import Document
except Exception:
    Document = None

load_dotenv()

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "career_compass.db"
CAREERS_PATH = APP_DIR / "data" / "careers.json"

st.set_page_config(
    page_title="CareerCompass AI",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------- PREMIUM UI -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.block-container { max-width: 1380px; padding-top: 1.1rem; padding-bottom: 3rem; }

[data-testid="stSidebar"] {
    border-right: 1px solid rgba(128,128,128,.15);
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.2rem; }

.hero {
    padding: 2.1rem 2.2rem;
    border-radius: 28px;
    background:
      radial-gradient(circle at 80% 10%, rgba(255,255,255,.18), transparent 28%),
      linear-gradient(135deg, #111827 0%, #312e81 55%, #7c3aed 100%);
    color: white;
    margin-bottom: 1.25rem;
    box-shadow: 0 18px 45px rgba(49,46,129,.22);
}
.hero .eyebrow {
    text-transform: uppercase; letter-spacing: .16em; font-size: .75rem;
    opacity: .75; font-weight: 700;
}
.hero h1 { font-size: 2.75rem; line-height: 1.05; margin: .35rem 0 .6rem; font-weight: 800; }
.hero p { max-width: 800px; font-size: 1.05rem; opacity: .88; margin: 0; }

.kpi {
    border: 1px solid rgba(128,128,128,.18);
    border-radius: 20px;
    padding: 1.15rem;
    background: rgba(255,255,255,.025);
    min-height: 115px;
}
.kpi-label { font-size: .78rem; text-transform: uppercase; letter-spacing: .08em; opacity: .65; font-weight: 700; }
.kpi-value { font-size: 1.55rem; font-weight: 800; margin-top: .35rem; }
.kpi-note { font-size: .8rem; opacity: .65; margin-top: .15rem; }

.section-title { font-size: 1.35rem; font-weight: 800; margin: 1.2rem 0 .75rem; }
.card {
    padding: 1.1rem 1.2rem;
    border: 1px solid rgba(128,128,128,.18);
    border-radius: 20px;
    background: rgba(255,255,255,.025);
    margin-bottom: .75rem;
}
.badge {
    display:inline-block; padding:.28rem .62rem; border-radius:999px;
    background:#ede9fe; color:#5b21b6; font-size:.75rem; margin:.12rem;
}
.muted { opacity: .65; font-size: .9rem; }
.score {
    font-size: 3.2rem; line-height: 1; font-weight: 800;
}
.small-title { font-size: .82rem; text-transform: uppercase; letter-spacing: .08em; font-weight: 700; opacity:.65; }
.stButton > button { border-radius: 12px; font-weight: 650; }
div[data-testid="stMetric"] {
    border: 1px solid rgba(128,128,128,.15);
    border-radius: 18px;
    padding: .75rem;
}
</style>
""", unsafe_allow_html=True)

# ----------------------------- DATA -----------------------------

def load_careers():
    if not CAREERS_PATH.exists():
        st.error(f"Career data file not found: {CAREERS_PATH}")
        st.write("Files available in project folder:")
        st.write([
            str(p) for p in APP_DIR.rglob("*")
            if p.is_file() and ".venv" not in str(p)
        ])
        st.stop()

    with open(CAREERS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


CAREERS = load_careers()

CAREERS = load_careers()
CAREER_TITLES = [c["title"] for c in CAREERS]

# ----------------------------- DATABASE -----------------------------
def init_db():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS profile (
        id INTEGER PRIMARY KEY CHECK (id=1),
        name TEXT, education TEXT, year TEXT, interests TEXT,
        skills TEXT, goal TEXT, hours INTEGER, timeline INTEGER,
        resume_text TEXT DEFAULT '',
        updated_at TEXT
    )""")
    # Lightweight migration for databases created by v1.
    cols = [r[1] for r in cur.execute("PRAGMA table_info(profile)").fetchall()]
    if "resume_text" not in cols:
        cur.execute("ALTER TABLE profile ADD COLUMN resume_text TEXT DEFAULT ''")
    cur.execute("""CREATE TABLE IF NOT EXISTS progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task TEXT UNIQUE, completed INTEGER DEFAULT 0
    )""")
    con.commit()
    con.close()

def get_profile():
    con = sqlite3.connect(DB_PATH)
    row = con.execute("""SELECT name, education, year, interests, skills, goal,
                         hours, timeline, resume_text FROM profile WHERE id=1""").fetchone()
    con.close()
    if not row:
        return None
    return {
        "name": row[0], "education": row[1], "year": row[2],
        "interests": json.loads(row[3] or "[]"),
        "skills": json.loads(row[4] or "[]"),
        "goal": row[5], "hours": row[6], "timeline": row[7],
        "resume_text": row[8] or ""
    }

def save_profile(p):
    con = sqlite3.connect(DB_PATH)
    con.execute("""INSERT OR REPLACE INTO profile
        (id,name,education,year,interests,skills,goal,hours,timeline,resume_text,updated_at)
        VALUES (1,?,?,?,?,?,?,?,?,?,?)""",
        (p["name"], p["education"], p["year"], json.dumps(p["interests"]),
         json.dumps(p["skills"]), p["goal"], p["hours"], p["timeline"],
         p.get("resume_text", ""), datetime.now().isoformat(timespec="seconds")))
    con.commit()
    con.close()

def get_progress():
    con = sqlite3.connect(DB_PATH)
    rows = con.execute("SELECT task, completed FROM progress ORDER BY id").fetchall()
    con.close()
    return {r[0]: bool(r[1]) for r in rows}

def set_progress(task, completed):
    con = sqlite3.connect(DB_PATH)
    con.execute("INSERT OR IGNORE INTO progress(task,completed) VALUES (?,?)", (task, int(completed)))
    con.execute("UPDATE progress SET completed=? WHERE task=?", (int(completed), task))
    con.commit()
    con.close()

init_db()

# ----------------------------- RESUME -----------------------------
def extract_resume(uploaded):
    if uploaded is None:
        return ""
    suffix = Path(uploaded.name).suffix.lower()
    try:
        if suffix == ".pdf" and PdfReader:
            reader = PdfReader(uploaded)
            return "\n".join((page.extract_text() or "") for page in reader.pages)
        if suffix == ".docx" and Document:
            doc = Document(uploaded)
            return "\n".join(p.text for p in doc.paragraphs)
        if suffix in {".txt", ".md"}:
            return uploaded.getvalue().decode("utf-8", errors="ignore")
    except Exception:
        return ""
    return ""

def detect_resume_skills(text):
    text_l = text.lower()
    catalog = {
        "Python":"python", "C/C++":"c++", "Java":"java", "HTML":"html",
        "CSS":"css", "JavaScript":"javascript", "SQL":"sql", "Git":"git",
        "Statistics":"statistics", "Basic Mathematics":"mathematics",
        "Machine Learning":"machine learning", "React":"react",
        "Linux":"linux", "Cloud":"cloud", "AWS":"aws", "Docker":"docker",
        "TensorFlow":"tensorflow", "PyTorch":"pytorch", "Node.js":"node.js"
    }
    found = [name for name, token in catalog.items() if token in text_l]
    return found

# ----------------------------- AI -----------------------------
def ai_client():
    key = os.getenv("GEMINI_API_KEY")
    if key and genai:
        return genai.Client(api_key=key)
    return None

def ask_ai(prompt):
    client = ai_client()
    if not client:
        return None
    try:
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=prompt
        )
        return response.text
    except Exception as e:
        st.warning(f"Gemini is unavailable right now. Using the built-in engine. ({e})")
        return None

def profile_context(p):
    return f"""
Student profile:
- Education: {p['education']} ({p['year']})
- Interests: {', '.join(p['interests'])}
- Current skills: {', '.join(p['skills'])}
- Career goal: {p['goal']}
- Learning time: {p['hours']} hours/week
- Timeline: {p['timeline']} weeks
"""

def heuristic_career_recommendations(p):
    scores = []
    interests = {x.lower() for x in p["interests"]}
    skills = {x.lower() for x in p["skills"]}
    for c in CAREERS:
        text = " ".join(c["interests"] + c["skills"]).lower()
        score = sum(1 for i in interests if i in text) + 0.5 * sum(1 for s in skills if s in text)
        if p["goal"].lower() in c["title"].lower():
            score += 3
        scores.append((score, c))
    scores.sort(key=lambda x: x[0], reverse=True)
    return [x[1] for x in scores[:3]]

def skill_gap(p, career):
    current = {s.lower() for s in p["skills"]}
    return [s for s in career["skills"] if s.lower() not in current]

def readiness_score(p, career):
    required = {s.lower() for s in career["skills"]}
    current = {s.lower() for s in p["skills"]}
    return round(100 * len(required & current) / max(1, len(required)))

def build_roadmap(p, career):
    gap = skill_gap(p, career)
    weeks = max(4, p["timeline"])
    chunks = []
    for i, item in enumerate(career["roadmap"]):
        start = int(i * weeks / len(career["roadmap"])) + 1
        end = max(start, int((i + 1) * weeks / len(career["roadmap"])))
        chunks.append({"weeks": f"{start}-{end}", **item})
    return chunks, gap

# ----------------------------- HEADER -----------------------------
st.markdown("""
<div class="hero">
  <div class="eyebrow">AI-powered career development platform</div>
  <h1>🧭 CareerCompass AI</h1>
  <p>Know where you stand. Choose where you want to go. Get a personalised plan for what to do next.</p>
</div>
""", unsafe_allow_html=True)

# ----------------------------- SIDEBAR -----------------------------
with st.sidebar:
    st.markdown("## 🧭 CareerCompass")
    st.caption("Your personal career command centre")
    profile = get_profile()
    if profile:
        st.success(f"Hi, {profile['name'] or 'Student'} 👋")
        st.caption(f"Goal: {profile['goal']}")
    else:
        st.info("Complete onboarding to unlock your dashboard.")
    st.divider()
    page = st.radio(
        "Navigate",
        ["🏠 Dashboard", "👤 Profile & Resume", "🧭 Career Explorer",
         "🔍 Skill Gap", "🗺️ Roadmap", "🚀 Projects", "📈 Progress",
         "🎯 Interview Prep", "🤖 AI Mentor"],
        label_visibility="collapsed"
    )
    st.divider()
    st.caption("MVP • Python + Streamlit + Gemini + SQLite")

# ----------------------------- DASHBOARD -----------------------------
if page == "🏠 Dashboard":
    p = get_profile()
    if not p:
        st.info("👋 Welcome! Start with **Profile & Resume** to create your personalised career plan.")
        st.stop()

    recs = heuristic_career_recommendations(p)
    prog = get_progress()
    done = sum(prog.values())
    total = len(prog)
    progress_pct = round(done / total * 100) if total else 0
    target = next((c for c in CAREERS if c["title"] == p["goal"]), recs[0])
    score = readiness_score(p, target)

    st.markdown(f"## Welcome back, {p['name'] or 'Student'}")
    st.caption("Here is your current career snapshot.")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="kpi"><div class="kpi-label">Career Goal</div><div class="kpi-value">{p["goal"]}</div><div class="kpi-note">Target direction</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="kpi"><div class="kpi-label">Readiness</div><div class="kpi-value">{score}%</div><div class="kpi-note">Skill match for target role</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="kpi"><div class="kpi-label">Skills</div><div class="kpi-value">{len(p["skills"])}</div><div class="kpi-note">Skills in your profile</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="kpi"><div class="kpi-label">Progress</div><div class="kpi-value">{progress_pct}%</div><div class="kpi-note">Roadmap/project completion</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">🎯 Career readiness</div>', unsafe_allow_html=True)
    st.progress(score / 100)
    if score < 40:
        st.warning("You are at the foundation stage. Focus on the highest-priority gaps before jumping into advanced projects.")
    elif score < 70:
        st.info("Good foundation. Closing your remaining gaps and completing one portfolio project can move you forward.")
    else:
        st.success("Strong skill alignment. Focus on depth, projects, interview preparation and real-world evidence.")

    left, right = st.columns([1.25, 1])
    with left:
        st.markdown('<div class="section-title">✨ Recommended career directions</div>', unsafe_allow_html=True)
        for c in recs:
            with st.container(border=True):
                st.markdown(f"### {c['title']}")
                st.write(c["description"])
                overlap = len(set(x.lower() for x in p["skills"]) & set(x.lower() for x in c["skills"]))
                match = round(overlap / max(1, len(c["skills"])) * 100)
                st.caption(f"Current skill alignment: {match}%")
                st.progress(match / 100)
    with right:
        st.markdown('<div class="section-title">⚡ Next best actions</div>', unsafe_allow_html=True)
        actions = [
            "Review my skill gaps",
            "Start my personalised roadmap",
            "Choose a portfolio project",
            "Prepare for interviews"
        ]
        for a in actions:
            st.markdown(f'<div class="card"><b>{a}</b><br><span class="muted">Open the corresponding module from the sidebar.</span></div>', unsafe_allow_html=True)

# ----------------------------- PROFILE -----------------------------
elif page == "👤 Profile & Resume":
    st.header("👤 Profile & Resume")
    st.caption("Build a profile that CareerCompass can use for personalised recommendations.")

    existing = get_profile() or {
        "name": "", "education": "B.Tech Computer Science", "year": "2nd Year",
        "interests": [], "skills": [], "goal": "Not sure", "hours": 10, "timeline": 12,
        "resume_text": ""
    }

    with st.form("profile_form"):
        name = st.text_input("Full name", existing["name"])
        education = st.text_input("Education", existing["education"])
        years = ["1st Year", "2nd Year", "3rd Year", "4th Year", "Graduate"]
        year = st.selectbox("Year", years, index=years.index(existing["year"]) if existing["year"] in years else 1)
        interests = st.multiselect(
            "Interests",
            ["Artificial Intelligence","Data Science","Web Development","Cybersecurity",
             "Cloud Computing","Problem Solving","UI/UX","Mobile Development"],
            default=existing["interests"]
        )
        skills = st.multiselect(
            "Current Skills",
            ["Python","C/C++","Java","HTML","CSS","JavaScript","SQL","Git",
             "Statistics","Basic Mathematics","Machine Learning","React","Linux","Cloud"],
            default=existing["skills"]
        )
        goal_options = ["Not sure"] + CAREER_TITLES
        goal = st.selectbox("Target career", goal_options, index=goal_options.index(existing["goal"]) if existing["goal"] in goal_options else 0)
        hours = st.slider("Available learning time (hours/week)", 2, 30, int(existing["hours"]))
        timeline = st.slider("Target timeline (weeks)", 4, 52, int(existing["timeline"]))
        uploaded = st.file_uploader("Upload resume (PDF, DOCX, TXT)", type=["pdf","docx","txt"])
        save = st.form_submit_button("Save Profile & Build My Plan 🚀", use_container_width=True)

    if save:
        resume_text = extract_resume(uploaded) if uploaded else existing.get("resume_text", "")
        resume_skills = detect_resume_skills(resume_text)
        merged_skills = list(dict.fromkeys(skills + resume_skills))
        save_profile({
            "name": name, "education": education, "year": year,
            "interests": interests, "skills": merged_skills, "goal": goal,
            "hours": hours, "timeline": timeline, "resume_text": resume_text
        })
        if resume_skills:
            st.success("Profile saved. Resume skills detected and added: " + ", ".join(resume_skills))
        else:
            st.success("Profile saved successfully.")
        st.rerun()

    p = get_profile()
    if p and p["resume_text"]:
        st.markdown("### 📄 Resume insights")
        detected = detect_resume_skills(p["resume_text"])
        st.write("Detected skills:", ", ".join(detected) if detected else "No supported skills detected automatically.")
        st.caption(f"Extracted resume text: {len(p['resume_text'])} characters")

# ----------------------------- CAREER EXPLORER -----------------------------
elif page == "🧭 Career Explorer":
    p = get_profile()
    st.header("🧭 Career Explorer")
    if not p:
        st.warning("Complete Profile & Resume first.")
        st.stop()

    query = st.text_input("Search careers", placeholder="Try: AI, web, security, cloud, data")
    if query:
        recs = [c for c in CAREERS if query.lower() in (c["title"] + " " + c["description"] + " " + " ".join(c["interests"])).lower()]
    else:
        recs = heuristic_career_recommendations(p)

    for c in recs:
        with st.expander(f"✨ {c['title']}  ·  {c['level']}"):
            col1, col2 = st.columns([1.6, 1])
            with col1:
                st.write(c["description"])
                st.write("**Why it may fit:**", c["fit"])
                st.write("**Core skills:** " + ", ".join(c["skills"]))
            with col2:
                match = round(len(set(x.lower() for x in p["skills"]) & set(x.lower() for x in c["skills"])) / max(1, len(c["skills"])) * 100)
                st.metric("Your current match", f"{match}%")
                st.progress(match / 100)

    st.markdown("### 🤖 AI career guide")
    if st.button("Generate personalised career advice"):
        prompt = f"""You are a practical technology career counsellor.
{profile_context(p)}
Career options: {', '.join(CAREER_TITLES)}
Recommend 2-3 realistic career directions. For each include fit, missing skills,
one portfolio project and the best next action. Be concise and actionable."""
        result = ask_ai(prompt)
        if result:
            st.markdown(result)
        else:
            st.info("Configure GEMINI_API_KEY to enable the AI career guide. The career explorer remains available.")

# ----------------------------- SKILL GAP -----------------------------
elif page == "🔍 Skill Gap":
    p = get_profile()
    st.header("🔍 Skill Gap & Readiness")
    if not p:
        st.warning("Complete Profile & Resume first.")
        st.stop()

    titles = CAREER_TITLES
    target = st.selectbox("Target role", titles, index=titles.index(p["goal"]) if p["goal"] in titles else 0)
    career = next(c for c in CAREERS if c["title"] == target)
    missing = skill_gap(p, career)
    score = readiness_score(p, career)

    a, b, c = st.columns(3)
    a.metric("Readiness", f"{score}%")
    b.metric("Current Skills", len(p["skills"]))
    c.metric("Priority Gaps", len(missing))
    st.progress(score / 100)

    left, right = st.columns(2)
    with left:
        st.markdown("### ✅ Skills you already have")
        if p["skills"]:
            st.write(" ".join([f'<span class="badge">{s}</span>' for s in p["skills"]]), unsafe_allow_html=True)
        else:
            st.caption("No skills added yet.")
    with right:
        st.markdown("### ⚠️ Skills to develop")
        if missing:
            st.write(" ".join([f'<span class="badge">{s}</span>' for s in missing]), unsafe_allow_html=True)
        else:
            st.success("No gaps detected in the current skill catalogue.")

    if st.button("🤖 Ask AI to prioritise my gaps", type="primary"):
        prompt = f"""Analyse this student's skill gap.
{profile_context(p)}
Target role: {target}
Required skills: {', '.join(career['skills'])}
Missing skills: {', '.join(missing)}
Return top 3 priority gaps, why each matters, a practical task for each,
and what can be learned in parallel. Fit it to the student's weekly time."""
        result = ask_ai(prompt)
        if result:
            st.markdown(result)
        else:
            st.info("Add GEMINI_API_KEY to enable AI prioritisation.")

# ----------------------------- ROADMAP -----------------------------
elif page == "🗺️ Roadmap":
    p = get_profile()
    st.header("🗺️ Personalised Learning Roadmap")
    if not p:
        st.warning("Complete Profile & Resume first.")
        st.stop()

    titles = CAREER_TITLES
    target = st.selectbox("Roadmap for", titles, index=titles.index(p["goal"]) if p["goal"] in titles else 0)
    career = next(c for c in CAREERS if c["title"] == target)
    roadmap, missing = build_roadmap(p, career)
    st.caption(f"{p['hours']} hours/week • {p['timeline']} weeks • {target}")

    current_progress = get_progress()
    for i, item in enumerate(roadmap, 1):
        task = f"{target} | {item['weeks']} | {item['focus']}"
        done = current_progress.get(task, False)
        with st.container(border=True):
            col1, col2 = st.columns([.6, 5])
            with col1:
                checked = st.checkbox("Done", value=done, key=f"road_{i}")
                if checked != done:
                    set_progress(task, checked)
                    st.rerun()
            with col2:
                st.markdown(f"### Phase {i}: {item['focus']}")
                st.caption(f"Weeks {item['weeks']}")
                st.write(item["activity"])
                st.write("**Outcome:** " + item["outcome"])

    if st.button("🤖 Generate AI-adjusted roadmap"):
        prompt = f"""Create a personalised learning roadmap.
{profile_context(p)}
Target: {target}
Missing skills: {', '.join(missing)}
Create a practical sequence with weekly milestones, tasks and outcomes.
Respect the available hours and timeline. Prioritise fundamentals before advanced topics."""
        result = ask_ai(prompt)
        if result:
            st.markdown(result)
        else:
            st.info("The built-in roadmap is ready. Configure GEMINI_API_KEY for AI-generated adjustments.")

# ----------------------------- PROJECTS -----------------------------
elif page == "🚀 Projects":
    p = get_profile()
    st.header("🚀 Portfolio Project Studio")
    if not p:
        st.warning("Complete Profile & Resume first.")
        st.stop()

    target = p["goal"] if p["goal"] != "Not sure" else heuristic_career_recommendations(p)[0]["title"]
    career = next(c for c in CAREERS if c["title"] == target)
    st.caption(f"Projects selected for: {target}")

    for project in career["project_details"]:
        with st.container(border=True):
            col1, col2 = st.columns([2, 1])
            with col1:
                st.markdown(f"### {project['name']}")
                st.write(project["description"])
                st.write("**Skills demonstrated:** " + ", ".join(project["skills"]))
            with col2:
                st.metric("Difficulty", project["difficulty"])
                st.caption("Suggested stack")
                st.write(", ".join(project["stack"]))
            if st.button(f"Add to my progress: {project['name']}", key=project["name"]):
                set_progress("Project: " + project["name"], False)
                st.success("Added to progress tracker.")

    if st.button("🤖 Generate a custom portfolio project"):
        prompt = f"""Suggest one strong portfolio project.
{profile_context(p)}
Target role: {target}
It must be achievable within the timeline, demonstrate 3-5 job-relevant skills,
have a clear MVP and an extension idea. Include title, problem, features, stack,
milestones and success criteria."""
        result = ask_ai(prompt)
        if result:
            st.markdown(result)
        else:
            st.info("Configure GEMINI_API_KEY to generate custom AI projects.")

# ----------------------------- PROGRESS -----------------------------
elif page == "📈 Progress":
    st.header("📈 Progress Tracker")
    prog = get_progress()
    if not prog:
        st.info("Complete roadmap tasks or add a project to start tracking progress.")
        st.stop()

    done = sum(prog.values())
    total = len(prog)
    pct = done / total if total else 0
    st.metric("Overall completion", f"{int(pct*100)}%")
    st.progress(pct)

    for task, completed in prog.items():
        checked = st.checkbox(task, value=completed, key=f"progress_{task}")
        if checked != completed:
            set_progress(task, checked)
            st.rerun()

# ----------------------------- INTERVIEW -----------------------------
elif page == "🎯 Interview Prep":
    p = get_profile()
    st.header("🎯 Interview Preparation")
    if not p:
        st.warning("Complete Profile & Resume first.")
        st.stop()

    target = p["goal"] if p["goal"] != "Not sure" else "Software Engineer"
    level = st.selectbox("Difficulty", ["Beginner", "Intermediate", "Advanced"])
    mode = st.selectbox("Interview mode", ["Technical", "Behavioural", "Mixed"])

    if st.button("Generate interview pack", type="primary"):
        prompt = f"""Create a compact interview-preparation pack.
{profile_context(p)}
Target role: {target}
Difficulty: {level}
Mode: {mode}
Include 8 questions, what a strong answer should cover, and 3 mistakes to avoid."""
        result = ask_ai(prompt)
        if result:
            st.markdown(result)
        else:
            st.markdown("""
### Starter interview pack
1. Tell me about your strongest project.
2. What technical skill are you improving right now?
3. How do you debug an issue you cannot explain?
4. Explain a concept from your target role simply.
5. What trade-off did you make in a project?
6. How do you learn a new technology?
7. Describe a time you solved a difficult problem.
8. What would you improve if you had another week?
""")

# ----------------------------- AI MENTOR -----------------------------
elif page == "🤖 AI Mentor":
    p = get_profile()
    st.header("🤖 AI Mentor")
    if not p:
        st.warning("Complete Profile & Resume first.")
        st.stop()

    st.caption("Ask questions and get guidance based on your saved profile.")
    examples = ["What should I learn this week?", "Which skill gap should I close first?",
                "Suggest a project for my current level.", "How can I improve my interview readiness?"]
    st.write("Try:")
    for e in examples:
        st.markdown(f"- {e}")

    question = st.text_area("Your question", placeholder="Type your career question...")
    if st.button("Ask Mentor", type="primary") and question.strip():
        prompt = f"""You are CareerCompass AI Mentor.
{profile_context(p)}
Give specific, realistic and actionable advice. Prefer a short plan over generic motivation.
Question: {question}"""
        result = ask_ai(prompt)
        if result:
            st.markdown(result)
        else:
            st.info("AI Mentor requires GEMINI_API_KEY. The rest of the MVP works without it.")

st.divider()
st.caption("CareerCompass AI • Hackathon MVP • Built for the AI-Powered Career Development Platform challenge.")
