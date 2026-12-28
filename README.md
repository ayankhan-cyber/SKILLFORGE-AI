# SkillForge AI

**Build Skills. Shape Your Future.**

SkillForge AI turns a syllabus into practical, verified skills. It finds a student's weak topics, gives them a project for each one, and checks that they understand the code they wrote. Submitting working code is not enough: students must also change it, debug related code and explain it.

This is a working prototype for Incursion 2027. It covers one subject, Python programming.

## How it works

1. **Add a syllabus** as a PDF or text.
2. **Check the topics** that were found.
3. **Take a short skill check.** The weakest topic becomes the first project.
4. **Complete the project** in four steps. A mentor gives hints along the way.

| Step | What the student does | Points |
| --- | --- | --- |
| Build | Writes code that passes the tests | 30 |
| Change | Updates it when the requirements change | 25 |
| Debug | Fixes a bug in someone else's code | 25 |
| Explain | Describes the reasoning in their own words | 20 |

A skill is verified only when all four steps are passed. The roadmap then picks the next project.

## Run it on Windows

1. Install [Python 3.12 or newer](https://www.python.org/downloads/) and [Node.js LTS](https://nodejs.org/).
2. Download this repository to a short path, such as `C:\Projects`.
3. Double-click `start.bat`. The first run downloads the packages it needs.
4. Open <http://127.0.0.1:8000>.

On macOS or Linux (not tested yet):

```bash
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt
(cd frontend && npm ci && npm run build)
backend/.venv/bin/python -m uvicorn app.main:app --app-dir backend
```

## Turn on the AI (free)

The app works without a key. In that built-in mode, topics are matched by keyword, hints are prepared in advance, and explanations get a basic keyword check. With Gemini, it reads the syllabus by meaning, gives hints about the student's own code, and reviews their reasoning.

1. Create a key at [Google AI Studio](https://aistudio.google.com).
2. Copy `backend/.env.example` to `backend/.env` and paste the key into it.
3. Restart the app.

Never commit `.env`. On the free plan, Google may use what you send to improve its products, so do not include personal details.

## Architecture

```text
React  ->  FastAPI  ->  LangGraph router
                          |- Academic Analyzer    finds topics (PyMuPDF reads the PDF)
                          |- Skill Assessment     marks the quiz
                          |- Project Architect    picks the project and support level
                          |- Practical Mentor     gives hints
                          |- Skill Verification   runs tests, reviews the explanation
                          `- Roadmap              records progress, asks for the next project
SQLite stores progress.   Gemini is optional.   Student code runs in a sandbox.
```

People wrote the projects and tests. The AI does not generate them, so it cannot pass or fail code by mistake.

## Tests

```powershell
cd backend
.venv\Scripts\python.exe -m pytest
```

The tests solve every challenge, follow the full student journey and try to break out of the sandbox.

## Known limits

- **Local use only.** Student code is screened, then runs in a separate process with time and memory limits. On Windows it also cannot start other programs. Before putting this online, run each submission in a container or virtual machine and add user accounts.
- **One subject**, with six topics and one project for each.
- **The keyword check is easy to fool.** Use Gemini for a meaningful review of explanations.

## Team

Aayan Sheikh (Team Leader), Ayan Khan, Mohammad Ali
