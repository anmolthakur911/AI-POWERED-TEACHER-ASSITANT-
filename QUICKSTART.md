# 🚀 Quick Start Guide — AI Teacher Assistant

## Prerequisites
- Python 3.10 or newer
- A Google Gemini API key (free at [aistudio.google.com](https://aistudio.google.com/app/apikey))

---

## Step 1 — Add Your Gemini API Key

1. Open the `.env` file in the project root folder
2. Replace the placeholder with your real key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

> **Don't have a key?** Get one free at [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)

---

## Step 2 — Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Step 3 — Start the Application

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

The server starts at → `http://127.0.0.1:5000`

---

## Step 4 — Use the App

Open your browser and go to:
```
http://127.0.0.1:5000
```

### How to do a Quiz:
1. Select a **subject** (Maths / Physics / Chemistry / English)
2. Select your **grade level**
3. Change mode to **✍️ Practice/Quiz**
4. Type `start quiz` or press the **Quiz** quick-action button
5. Answer each question — the AI grades you out of 10
6. Watch your **Scoreboard** update in real time!

### How to upload a PDF:
1. Select a **subject** from the dropdown
2. In the right panel → pick your PDF file
3. Click **Upload PDF**
4. It appears in your subject's study materials list

---

## ⚙️ Configuration (`.env`)

| Variable | Description | Default |
|---|---|---|
| `GEMINI_API_KEY` | Your Gemini API key | *(required)* |
| `GEMINI_MODEL` | Gemini model to use | `gemini-1.5-flash` |
| `PORT` | Server port | `5000` |
| `DEBUG` | Enable debug mode | `True` |
| `OFFLINE_MODE` | Use cached responses only | `False` |
| `CACHE_ENABLED` | Enable response caching | `True` |

---

## 🔧 Troubleshooting

| Error | Fix |
|---|---|
| `GEMINI_API_KEY is not set` | Edit `.env` and add your key, then restart |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| `Port 5000 in use` | Set `PORT=8000` in `.env` |
| Blank page / 500 error | Check `logs/` folder for details |

---

**Happy Learning! 🎓**
