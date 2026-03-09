# 🔑 API Key Setup — Google Gemini

This project uses the **Google Gemini API** for all AI features (quiz generation, answer grading, explanations, etc.).

---

## Step 1 — Get Your Free Gemini API Key

1. Go to [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the key (it looks like `AIza...`)

> ✅ Gemini API has a **free tier** with generous usage limits — no credit card needed to start.

---

## Step 2 — Add the Key to Your Project

Open the `.env` file in the project root and update this line:

```env
GEMINI_API_KEY=AIzaSy...your_actual_key_here...
```

Save the file, then restart the server.

---

## Step 3 — Verify It Works

Start the app:
```bash
python app.py
```

Then open: `http://127.0.0.1:5000`

Select a subject, type a message, and you should get an AI response. ✅

If you see an error about the API key — double-check that:
- The `.env` file is saved in the **project root** (same folder as `app.py`)
- There are no extra spaces around the `=` sign
- You restarted the server after saving `.env`

---

## Available Gemini Models

You can change the model in `.env`:

```env
GEMINI_MODEL=gemini-1.5-flash    # Fast, free tier — default ✅
GEMINI_MODEL=gemini-1.5-pro      # More capable, larger quota usage
GEMINI_MODEL=gemini-2.0-flash    # Latest, fastest
```

---

## Rate Limits (Free Tier)

| Limit | Value |
|---|---|
| Requests per minute | 15 |
| Requests per day | 1,500 |
| Input tokens per minute | 1,000,000 |

These are the current free-tier limits for `gemini-1.5-flash`. They are more than sufficient for personal and classroom use.

---

## Security Notes

- ⚠️ Never share or commit your `.env` file
- The `.env` file is already listed in `.gitignore`
- Your key is only used server-side — it is never exposed to the browser
