# Schedulini

Schedulini is a lightweight AI-powered assistant that helps students plan their university schedules with ease. Using browser automation, Schedulini extracts real-time course offerings—including timings, instructors, and course codes—from the Canadian University Dubai portal. Students can then interact with the app through a chat interface to ask natural language questions like "Show me all second-year courses" or "Who's teaching Operating Systems?". Built with Streamlit and powered by either Gemini (cloud) or Ollama (local) LLMs, Schedulini combines smart automation with intuitive querying to make course selection simple, fast, and stress-free.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate   # .\.venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env   # then fill in GOOGLE_API_KEY (for the Gemini option)
```

To use the **Local (Ollama)** option instead, install [Ollama](https://ollama.com) and pull a model (default: `llama3.2:1b`).

## Run

```bash
streamlit run agent.py
```

1. Pick Cloud (Gemini) or Local (Ollama).
2. Enter your CUD portal credentials (they are passed to the browser agent as sensitive data and are never stored).
3. Pick a term and click **Run Agent** — extracted courses are saved to `courses.csv`.
4. Ask questions about the extracted courses in the chat panel.

## Project layout

| File | Purpose |
|---|---|
| `agent.py` | Streamlit UI + browser-use agent orchestration |
| `courses.py` | Pure course model, JSON parsing, and CSV export (unit-tested, no UI/LLM deps) |
| `visuals.py` | Streamlit CSS theming |
| `tests/` | Offline unit tests: `python -m pytest tests/` |

## Notes on the 2026-07 cleanup

- `.env` is no longer tracked by git — use `.env.example` as the template. If the repo history ever contained real keys, rotate them.
- Credentials are now required before the agent runs (previously `default_username`/`default_password` were silently substituted) and are no longer interpolated into the LLM prompt text.
- Course parsing moved into `courses.py`, fixing an extraction bug where an unclosed `[` block was sliced incorrectly, and giving the linked list an O(1) append.
- `testlocal.py` (a stale near-duplicate of `agent.py`) was removed.
