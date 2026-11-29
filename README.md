
# 🧭 CareerCompass AI — Hackathon MVP

**AI-Powered Career Development Platform**

CareerCompass AI helps students move from **career confusion → skill clarity → personalised roadmap → portfolio projects → measurable progress → interview preparation**.

This project is designed around the provided hackathon problem statement. The required challenge capabilities include user onboarding, career exploration, skill assessment, AI skill-gap analysis, personalised roadmaps, project recommendations, progress tracking and meaningful AI integration.

## ✨ What makes this version stronger

- Premium responsive Streamlit dashboard
- Career readiness score
- Resume upload: PDF / DOCX / TXT
- Automatic resume skill extraction
- Career matching
- Skill-gap analysis
- Personalised roadmap
- AI-adjusted roadmap
- Portfolio project studio
- Progress tracker with SQLite persistence
- Interview preparation
- Profile-aware AI Mentor
- Gemini AI integration with graceful fallback when no API key is present
- VS Code setup scripts
- Clean GitHub-ready structure

## 🧩 Project Structure

```text
career-compass-ai/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
├── run_windows.bat
├── setup_windows.bat
├── .vscode/
│   └── settings.json
└── data/
    └── careers.json
```

## 💻 Requirements

- Windows 10/11 or macOS/Linux
- Python 3.10+
- VS Code recommended
- Internet connection for Gemini AI features

## 🚀 Run in VS Code — Windows

### Option A: easiest method

1. Extract the ZIP.
2. Open the extracted `career-compass-ai` folder in VS Code.
3. Double-click `setup_windows.bat`.
4. After installation, double-click `run_windows.bat`.

### Option B: VS Code Terminal

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The browser will open automatically. If it does not, open the local URL shown in the terminal.

## 🤖 Enable Gemini AI

Create a file named `.env` in the project root:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
GEMINI_MODEL=gemini-2.5-flash
```

**Never commit `.env` to GitHub.** It is already included in `.gitignore`.

Without an API key, the core MVP still works using the built-in recommendation engine.

## 🎯 Main User Journey

```text
Profile + Resume
       ↓
Career Explorer
       ↓
Career Readiness Score
       ↓
Skill Gap Analysis
       ↓
Personalised Roadmap
       ↓
Portfolio Projects
       ↓
Progress Tracking
       ↓
Interview Preparation
       ↓
AI Mentor
```

## 🧠 AI Features

Gemini is used for:

- Personalised career advice
- Skill-gap prioritisation
- AI-adjusted learning roadmaps
- Custom portfolio project generation
- Interview preparation
- Profile-aware AI Mentor

AI-assisted development was used for architecture, implementation support, prompt design, debugging and documentation. The resulting code should be reviewed and tested by the project team.

## 🛠️ Tech Stack

- **Python**
- **Streamlit**
- **Google Gemini API**
- **SQLite**
- **JSON**
- **PyPDF**
- **python-docx**
- **python-dotenv**
- **Git / GitHub**

## 🏆 Challenge Alignment

| Requirement | Implementation |
|---|---|
| User Onboarding | Profile & Resume |
| Career Exploration | Career Explorer |
| Skill Assessment | Skills + resume extraction |
| Skill Gap | Target-role comparison |
| Personalised Roadmap | Roadmap + Gemini |
| Projects | Portfolio Project Studio |
| Progress | SQLite tracker |
| AI Integration | Gemini career guidance, roadmap, projects, interviews and mentor |
| Practical Value | Actionable learning tasks |
| Adaptability | Profile, skill, time and timeline based recommendations |

## 📊 Career Readiness Score

The current MVP calculates:

```text
Readiness =
(Current required-role skills matched / Total required-role skills) × 100
```

This is intentionally transparent and easy to demonstrate during judging.

## 🌟 Future Innovation

Possible extensions:

- Resume-to-job-description matching
- Real job API integration
- Adaptive weekly roadmap
- AI-generated weekly progress review
- Portfolio quality scoring
- Career comparison mode
- Gamification and streaks
- LinkedIn/GitHub portfolio analysis
- Skill evidence and certificate tracking

## 🎥 Demo Video

The hackathon requires a working-project screen recording in the README.

Replace the placeholder below after recording:

```text
[▶ Watch Working Demo](YOUR_GOOGLE_DRIVE_VIDEO_LINK)
```

Make sure the Google Drive file is accessible to evaluators.

## 🌐 Live Demo

After deployment:

```text
[🚀 Open Live Demo](YOUR_DEPLOYED_APP_LINK)
```

## 📌 GitHub Submission Checklist

- [ ] Repository is public
- [ ] `README.md` is in root
- [ ] Source code uploaded
- [ ] `requirements.txt` uploaded
- [ ] AI tools/APIs/models documented
- [ ] `.env` NOT uploaded
- [ ] Working demo recorded
- [ ] Demo link added to README
- [ ] Project tested on a clean machine
- [ ] Live demo link added if deployed

## 👥 Team

**Team Name:** YOUR_TEAM_NAME

**Members:**
- Member 1 — Role
- Member 2 — Role
- Member 3 — Role
- Member 4 — Role

## ⚠️ Disclaimer

Career recommendations are guidance and do not guarantee employment outcomes. Students should validate recommendations against their own interests, education and current industry requirements.
