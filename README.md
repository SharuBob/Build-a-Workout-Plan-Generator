# Workout Plan Generator

Single-page Streamlit app that takes structured fitness inputs and generates a weekly workout plan via Groq.

## Setup

### Groq API key

You only need to do this once.

1. Go to **[console.groq.com](https://console.groq.com/keys)** and sign up — email, Google, or GitHub all work. No credit card needed.
2. In the left sidebar, click **API Keys** → **Create API Key**.
3. Give it a name and click **Create**.
4. **Copy the key immediately** — Groq shows it to you exactly once.
5. Copy `.env.sample` to `.env` and fill in the values:
   ```
   GROQ_API_KEY=your_key_here
   GROQ_MODEL=openai/gpt-oss-20b
   ```
6. Never commit `.env` — this project's `.gitignore` already excludes it.

### Sync dependencies

```bash
uv sync
```

## Run

```bash
uv run streamlit run app.py
```

After a plan is generated it stays on the page across reruns. You can **Regenerate** a different variation, **download** it as `.md` or `.txt`, or **swap** one exercise at a time.
