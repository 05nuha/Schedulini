# 🎓 Schedulini

Schedulini is a lightweight AI-powered assistant that helps students plan their university schedules with ease. Using browser automation, Schedulini extracts real-time course offerings—including timings, instructors, and course codes—from the Canadian University Dubai portal. Students can then interact with the app through a chat interface to ask natural language questions like “Show me all second-year courses” or “Who’s teaching Operating Systems?”. Built with Streamlit and powered by either Gemini (cloud) or Ollama (local) LLMs, Schedulini combines smart automation with intuitive querying to make course selection simple, fast, and stress-free.

Instead of manually searching through the university portal, Schedulini automatically extracts live course data and allows students to ask questions such as:

- "Show me all second-year courses."
- "Who is teaching Operating Systems?"
- "Which courses are available on Mondays?"
- "What courses are taught by Professor X?"

The application combines browser automation with Large Language Models (LLMs) to provide an intuitive conversational interface for course discovery.

---

## Features

- 🤖 AI-powered natural language course search
- 🌐 Automated extraction of live course offerings from the CUD Student Portal
- 📚 Course filtering by instructor, schedule, code, and title
- ☁️ Support for Google Gemini
- 💻 Local inference using Ollama
- 📄 Automatic CSV generation from extracted course data
- 🖥️ Streamlit web interface

---

## Tech Stack

- Python
- Streamlit
- LangChain
- Google Gemini API
- Ollama
- Browser Use
- CSV
- AsyncIO

---

## How It Works

1. User logs into the CUD Student Portal.
2. Browser automation navigates to the selected academic term.
3. Course offerings are extracted from every available page.
4. The extracted data is parsed into structured course objects.
5. Course data is exported to CSV.
6. The AI assistant answers natural language questions using the extracted schedule.

---

## Installation

Clone the repository

```bash
git clone https://github.com/05nuha/Schedulini.git
cd Schedulini
```

Install dependencies

```bash
pip install -r requirements.txt
```

Create a `.env` file

```env
GOOGLE_API_KEY=your_api_key
CUD_USERNAME=your_username
CUD_PASSWORD=your_password
```

Run

```bash
streamlit run agent.py
```

---

## Example Questions

- Show me all Programming courses.
- Which courses are on Tuesday?
- Who teaches Network Management?
- Show courses between 2 PM and 4 PM.
- Which courses still have available seats?

---

## Future Improvements

- Schedule conflict detection
- Personalized timetable generation
- Calendar export
- Degree requirement tracking
- Multi-university support

---

## Contributors

Developed collaboratively as a university project.