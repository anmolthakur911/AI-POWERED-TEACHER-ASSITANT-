# 🎓 AI-Powered Teacher Assistant

A smart, AI-driven web application that helps students study through interactive quizzes, subject-based chatting, score tracking, and organized study material uploads — all powered by Google Gemini.

---

## ✨ Features

### 💬 AI Chatbot (Center Panel)
- Select from **Maths, Physics, Chemistry, or English**
- Choose your **grade level** (Elementary, Middle, High School)
- Switch between **Learn** mode (Q&A explanations) and **Practice/Quiz** mode (10–15 question interactive quiz)
- Answers are **graded out of 10** with AI feedback

### 📊 Scoreboard (Left Panel)
- Tracks your performance **per subject** with percentage scores
- Color-coded progress bars (Green/Yellow/Red)
- Automatically identifies your **strongest** and **weakest** subjects
- Updates in real time after every quiz answer

### 📁 Study Materials (Right Panel)
- Upload PDFs **organized by subject**
- Browse all uploaded study resources
- Stored locally in the `uploads/pdfs/` directory

### 🎮 Gamification
- **XP (Experience Points)** earned after each interaction
- **Level system** (Beginner → Expert) shown in the chat header
- Animated XP bar and level badge

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+ · Flask 3.0 |
| AI | Google Gemini API (`gemini-1.5-flash`) |
| Database | SQLite 3 |
| Frontend | HTML5 · CSS3 · Vanilla JavaScript |
| Fonts | Google Fonts (Inter) · Font Awesome 6 |

---

## 🚀 Quick Start

### 1. Clone / Download the project

```bash
# If using git
git clone <your-repo-url>
cd "AI-POWERED TEACHER ASSISTANT"
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure your Gemini API key

Copy `.env.example` to `.env` and fill in your key:

```bash
cp .env.example .env
```

Then open `.env` and set:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

> Get a free API key at [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)

### 4. Run the application

**Windows:**
```batch
start.bat
```

**Linux / Mac:**
```bash
chmod +x start.sh && ./start.sh
```

**Or manually:**
```bash
python app.py
```

### 5. Open in browser

```
http://127.0.0.1:5000
```

---

## 📁 Project Structure

```
AI-POWERED TEACHER ASSISTANT/
│
├── app.py                  # Flask application entry point
├── config.py               # Configuration loader (reads .env)
├── requirements.txt        # Python dependencies
├── .env                    # Your local secrets (NOT committed)
├── .env.example            # Template for .env
│
├── ai/                     # AI / LLM layer
│   ├── llm_client.py       # Gemini API client
│   ├── prompt_templates.py # All AI prompt templates
│   ├── response_formatter.py
│   └── ollama_client.py    # Offline fallback (optional)
│
├── routes/                 # Flask route blueprints
│   ├── chat_routes.py      # Main chat & quiz grading
│   ├── score_routes.py     # Scoreboard API
│   ├── pdf_routes.py       # PDF upload/list API
│   ├── progress_routes.py  # Progress page
│   └── ...
│
├── database/
│   ├── db_manager.py       # SQLite database manager
│   ├── schema.sql          # Database schema
│   └── teacher_assistant.db
│
├── utils/
│   ├── gamification.py     # XP / level system
│   ├── cache_manager.py    # Response caching
│   ├── logger.py
│   └── validators.py
│
├── web/
│   ├── templates/          # Jinja2 HTML templates
│   │   ├── base.html       # Master layout
│   │   ├── index.html      # Main chat page ★
│   │   └── progress.html
│   │
│   └── static/
│       ├── css/
│       │   ├── style.css   # Global styles + glassmorphism
│       │   └── chat.css    # 3-column layout + chat UI
│       ├── js/main.js      # Frontend JS
│       └── img/            # Floating educational icons
│
└── uploads/pdfs/           # Student uploaded PDFs
```

---

## ⚙️ Configuration

All settings live in `.env`:

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-1.5-flash

FLASK_ENV=development
DEBUG=True
HOST=127.0.0.1
PORT=5000

OFFLINE_MODE=False
CACHE_ENABLED=True
```

---

## 🔧 Troubleshooting

| Problem | Solution |
|---|---|
| `GEMINI_API_KEY is not set` | Add your key to `.env` and restart |
| `Module not found` | Run `pip install -r requirements.txt` |
| `Port 5000 already in use` | Set `PORT=8000` in `.env` |
| Slow first response | Normal — first request initializes the AI connection |

---

## 📝 License

This project is for educational purposes.

**Happy Learning! 🎓**
