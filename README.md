![TalkChar — the AI technical interview studio](./docs/images/talkchar-banner.png)

<p align="center">
  <strong>Practice the interview. Hear the conversation. Leave with useful feedback.</strong><br>
  A resume-aware, voice-driven technical interview demo built with React and FastAPI.
</p>

<p align="center">
  <img alt="React 19" src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=111827">
  <img alt="Vite 7" src="https://img.shields.io/badge/Vite-7-646CFF?logo=vite&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="Gemini, Groq, optional Vertex AI" src="https://img.shields.io/badge/LLM-Gemini%20%7C%20Groq-8067D8">
  <img alt="Cartesia voice" src="https://img.shields.io/badge/Voice-Cartesia-ED8A45">
</p>

<p align="center">
  <a href="#-what-talkchar-does">What it does</a> ·
  <a href="#-architecture-at-a-glance">Architecture</a> ·
  <a href="#-run-it-locally">Run locally</a> ·
  <a href="#-deploy-to-vercel-and-render">Deploy</a> ·
  <a href="#-how-the-live-interview-works">How it works</a> ·
  <a href="#-api-and-websocket">API</a> ·
  <a href="#-talking-points">Talking points</a>
</p>

---

## 👋 What TalkChar does

TalkChar turns a resume into a **personalized technical interview practice
session**. The candidate speaks or types; an AI interviewer asks role-aware
questions, speaks its replies, and provides a structured scorecard at the end.

| Start with | Practice with | Finish with |
|---|---|---|
| A PDF resume, target role, and difficulty | A live conversation with a speaking interviewer and animated avatar | A rubric-based scorecard, downloadable as JSON or Markdown |

> **The short version:** TalkChar combines resume understanding, a live
> WebSocket conversation, streamed text-to-speech, a lip-synced SVG avatar,
> and structured interview feedback in one application.

### ✨ Highlights

- **Questions grounded in the resume** — projects, skills, weak spots, and
  targeted probes are extracted before the interview.
- **Natural, responsive conversation** — the interviewer streams one sentence
  at a time instead of waiting for a long answer to finish.
- **Voice with a visual presence** — Cartesia produces speech and phoneme
  timings; the browser plays the audio and animates the SVG avatar.
- **Flexible candidate input** — use browser speech recognition or type an
  answer. Interruptions and silence nudges are supported.
- **Clear feedback** — scores cover technical depth, communication,
  problem-solving, and resume alignment.
- **Bring your own provider** — Gemini API, Groq, or optional Vertex AI for
  language-model requests; Cartesia for interviewer speech.

**Important:** This is a practice and demonstration tool. Its AI-generated
scorecard is feedback, **not an employment decision**.

## 🗺️ Architecture at a glance

The browser handles the experience; the FastAPI backend coordinates the
conversation and calls external providers. API keys stay on the backend.

![TalkChar architecture: React browser, FastAPI backend, a selected LLM provider, and Cartesia speech synthesis](./docs/images/talkchar-architecture.png)

### The interview, step by step

![Five-step interview flow: set up, understand the resume, interview, evaluate, and export feedback](./docs/images/talkchar-interview-flow.png)

| Step | What happens |
|---|---|
| **1. Set up** | Upload a PDF, enter a role, and choose `standard`, `strict`, or `bar_raiser`. |
| **2. Understand** | The backend asks the selected LLM to create a typed resume blueprint. |
| **3. Interview** | The browser connects over WebSocket; answers and interviewer turns are sent as text. |
| **4. Evaluate** | The backend evaluates the transcript against a four-part rubric. |
| **5. Take it away** | Review the scorecard and export JSON or Markdown. |

### A closer look at the live voice turn

```text
Candidate speaks or types
          │
          ▼
Browser sends answer text over WebSocket
          │
          ▼
LLM streams sentence metadata ──► bounded queue (max 4 items)
                                          │
                                          ▼
                                  Cartesia synthesizes
                                          │
                           PCM audio + phoneme timings
                                          │
                                          ▼
                    Browser plays audio + animates avatar
```

The queue lets language generation and speech synthesis overlap while keeping
the amount of buffered work bounded. TTS runs in a thread pool so its blocking
SDK call does not block FastAPI's event loop.

## 🧩 Screens and interview stages

### The three screens

1. **Setup** — upload the resume PDF, choose a role, and set interview
   difficulty.
2. **Interview room** — answer by voice or text, follow the transcript, watch
   the avatar, and interrupt speech when needed.
3. **Scorecard** — see the overall result, rubric, strengths, red flags, and
   per-question feedback; export the result.

### The conversation stages

```text
Intro / greeting
      ↓
Resume probe ── 3 candidate answers
      ↓
Technical deep dive ── 3 candidate answers
      ↓
Behavioral ── 2 candidate answers
      ↓
Wrap-up ── candidate ends interview and requests evaluation
```

The stage and transcript live in the backend's in-memory `SessionStore`.
Restarting the backend clears active sessions.

## 🛠️ Technology, in plain language

| Part | Technology | Why it is here |
|---|---|---|
| User interface | React 19 + Vite 7 | Setup, interview, and scorecard screens |
| Backend API | FastAPI + Uvicorn | REST endpoints, WebSocket, and async turn coordination |
| Data validation | Pydantic | Validate resume blueprints, sentence metadata, and scorecards |
| Language model | Gemini API, Groq, or optional Vertex AI | Resume parsing, question generation, and evaluation |
| Speech synthesis | Cartesia | Generate interviewer speech and phoneme timestamps |
| Candidate speech | Browser Web Speech API | Optional speech recognition; typed answers remain available |
| Audio and avatar | Web Audio API + React SVG/CSS | Play PCM audio and animate the interviewer |
| PDF support | `pypdf` | Extract selectable text for the Groq resume path |

### Repository map

```text
talkCharv3/
├── README.md
├── docs/
│   └── images/                  # PNG previews and editable SVG artwork sources
├── backend/
│   ├── app.py                   # REST routes, WebSocket, turn orchestration
│   ├── config.py                # Provider settings and selection
│   ├── interview_prompts.py     # Resume, interview, and evaluation prompts
│   ├── llm_service.py           # Provider calls and structured output parsing
│   ├── schemas.py               # Typed request, response, and stage models
│   ├── session_store.py         # In-memory interview sessions and progression
│   ├── tts_service.py           # Cartesia synthesis and audio/phoneme assembly
│   ├── requirements.txt
│   ├── .env.example
│   └── tests/
│       ├── test_config.py       # Provider-selection regression tests
│       └── smoke_test.py        # Live provider end-to-end smoke test
└── frontend/
    ├── package.json
    └── src/
        ├── App.jsx              # Setup → interview → scorecard flow
        ├── pages/               # The three user-facing screens
        ├── hooks/               # WebSocket, voice capture, and audio playback
        ├── avatar/              # SVG interviewer, motion, and viseme mapping
        └── audio/               # Shared browser AudioContext
```

## 🚀 Run it locally

### 1. Install prerequisites

- **Python 3.10+**
- **Node.js 20.19+ or 22.12+** (Vite 7 requirement; npm is included)
- Chrome or Edge recommended for browser speech recognition
- Internet access and provider credentials for a live interview

### 2. Install backend dependencies

Open PowerShell:

```powershell
Set-Location 'C:\path\to\talkCharv3\backend'
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

If the virtual environment already exists, you can skip its creation. Add
provider credentials to `backend/.env` as described below. Keep the keys
private and do not commit this file.

### 3. Configure the providers

TalkChar needs **one language-model provider** and **Cartesia** for interviewer
speech. Vertex AI is optional; the Gemini Developer API works with an API key
and does not require a Google Cloud project or ADC.

```dotenv
LLM_PROVIDER=auto
GOOGLE_CLOUD_PROJECT=

GEMINI_API_KEY=your-gemini-api-key
GEMINI_INTERVIEW_MODEL=gemini-3.5-flash-lite
GEMINI_EVAL_MODEL=gemini-3.5-flash-lite

# Optional alternative. To select Groq, set LLM_PROVIDER=groq.
GROQ_API_KEY=your-groq-api-key
GROQ_INTERVIEW_MODEL=openai/gpt-oss-120b
GROQ_EVAL_MODEL=openai/gpt-oss-120b

CARTESIA_API_KEY=your-cartesia-api-key
CARTESIA_VOICE_ID=6ccbfb76-1fc6-48f7-b71d-91ac6298247b
CARTESIA_MODEL=sonic-3
CARTESIA_LANGUAGE=en

# Recommended for local development; debug logs can contain transcript text.
ENABLE_DEBUG_LOGS=false
DEBUG_LOG_DIR=debug_logs
```

**Provider selection**

| `LLM_PROVIDER` | What it selects |
|---|---|
| `auto` | Vertex if a real project is configured; otherwise Gemini if its key exists; otherwise Groq |
| `gemini_api` | Gemini Developer API using `GEMINI_API_KEY` |
| `groq` | Groq using `GROQ_API_KEY` |
| `vertex` | Vertex AI using a Google Cloud project and Application Default Credentials |

`auto` prefers Vertex, then Gemini, then Groq. If the selected provider returns
a transient rate-limit, overload, server, timeout, or connection error, TalkChar
tries the other configured provider once. Gemini/Vertex can fail over to Groq;
Groq can fail over to Gemini or Vertex. This does not retry invalid credentials,
unsupported models, malformed output, or other permanent errors. If both keys
are set with no project, Gemini is primary and Groq is the backup. Set
`LLM_PROVIDER=groq` to choose Groq as primary. Model availability can vary by
account; change the matching model setting if needed.

**Get credentials:** [Gemini API key](https://aistudio.google.com/app/apikey) ·
[Groq API key](https://console.groq.com/keys) ·
[Cartesia](https://play.cartesia.ai/)

> Never put provider keys in frontend files or `VITE_*` variables. Those values
> are exposed to the browser. The ignored `backend/.env` file is the local
> configuration file; `.env.example` is only a template.

### 4. Install frontend dependencies

In a second PowerShell window:

```powershell
Set-Location 'C:\path\to\talkCharv3\frontend'
npm ci
```

Optional frontend URLs can be set in `frontend/.env`:

```dotenv
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_BASE_URL=ws://localhost:8000
```

The app uses these local URLs by default.

### 5. Start both services

**Terminal 1 — backend**

```powershell
Set-Location 'C:\path\to\talkCharv3\backend'
.\.venv\Scripts\python.exe -m uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

Check that it is responding: <http://localhost:8000/api/health>

Expected response:

```json
{"status":"ok"}
```

**Terminal 2 — frontend**

```powershell
Set-Location 'C:\path\to\talkCharv3\frontend'
npm run dev -- --host 127.0.0.1
```

Open <http://localhost:5173>, allow microphone access if you want voice input,
and start an interview. Typed answers work as an alternative. Stop each
service with **Ctrl+C** in its terminal. Restart the backend after editing
`backend/.env`.

## ☁️ Deploy to Vercel and Render

The recommended split is **Vercel for the static React/Vite frontend** and
**Render for the FastAPI backend**. The frontend is served globally; Render
supports the backend's persistent WebSocket interview turns. The root
[`render.yaml`](./render.yaml) is a Render Blueprint for the backend. Vercel
does not need an extra config file: set its project root to `frontend`.

### 1. Push the deployment files to GitHub

Commit and push `render.yaml`, `frontend/.env.example`, and the backend origin
configuration before creating the services. Do not commit `backend/.env` or
put real provider keys in frontend variables.

### 2. Deploy the backend on Render

1. In Render, choose **New → Blueprint** and connect the GitHub repository
   containing TalkChar.
2. Render finds `render.yaml` and creates the `talkchar-backend` Web Service.
   The config sets `backend` as its root, installs `backend/requirements.txt`,
   starts Uvicorn on Render's `$PORT`, and checks `/api/health`.
3. Enter the requested secret values in Render's environment setup:
   `GEMINI_API_KEY`, `GROQ_API_KEY`, `CARTESIA_API_KEY`, and
   `FRONTEND_ORIGINS`. Both LLM keys are needed for automatic outage failover.
   For `FRONTEND_ORIGINS`, you can temporarily use
   `https://example.vercel.app`; replace it with the real Vercel production
   origin in step 4. Use only the origin (scheme and hostname), with no path
   or trailing slash.
4. Wait for the deploy to finish. Copy the service URL, for example
   `https://talkchar-backend.onrender.com`, and check
   `https://YOUR-RENDER-SERVICE.onrender.com/api/health` returns
   `{"status":"ok"}`.

The Blueprint selects `auto`, which prefers Gemini when its key is present and
uses Groq as a backup for transient Gemini outages. Both keys must be present
in Render for this failover to work. Groq resume parsing requires a PDF with
selectable text; scanned/image-only resumes need OCR first.

### 3. Deploy the frontend on Vercel

1. In Vercel, choose **Add New → Project**, import the same GitHub repository,
   and set **Root Directory** to `frontend`.
2. Use the detected Vite settings: install `npm ci`, build `npm run build`,
   output directory `dist`.
3. Add these project environment variables, replacing the host with your
   Render service hostname:

   ```dotenv
   VITE_API_BASE_URL=https://YOUR-RENDER-SERVICE.onrender.com
   VITE_WS_BASE_URL=wss://YOUR-RENDER-SERVICE.onrender.com
   ```

4. Deploy and copy the Vercel production origin, such as
   `https://talkchar-ai-interview-studio.vercel.app`.
5. In Render, replace the temporary `FRONTEND_ORIGINS` value with that exact
   Vercel origin, save the change, and let Render redeploy.

Vite embeds `VITE_*` values during the build. If you change either URL later,
redeploy the Vercel frontend. The browser must use `wss://` for WebSockets
when the site is served over HTTPS.

### 4. Verify the deployed app

- Open the Vercel URL and confirm the setup page loads.
- Check the Render `/api/health` endpoint returns `{"status":"ok"}`.
- Start an interview with a text-based PDF and test resume parsing, one
  WebSocket turn, Cartesia audio, and scorecard evaluation.
- If setup works but the live interview cannot connect, check the Vercel
  `VITE_WS_BASE_URL` and Render `FRONTEND_ORIGINS` values.

### Hosting limits and safety

- Render's Free Web Services sleep after 15 minutes without inbound traffic
  and can take about a minute to wake. The interview WebSocket now sends a
  heartbeat while connected to reduce idle disconnects. This does not prevent
  cold starts before an interview or protect sessions from a restart/redeploy.
  Choose an always-on paid Render instance if you need no cold starts.
- Sessions are in memory. A restart, redeploy, or sleep can clear an active
  interview; this demo has no persistent database.
- The backend currently has no user authentication or per-user quota. Anyone
  who can use a public deployment may trigger requests using your provider
  accounts. Keep provider spending limits enabled, avoid sensitive resumes,
  and don't treat a public demo as a private service.
- Browser speech recognition support varies by browser. Typed answers remain
  available when voice input is unsupported.

## 🧠 How the live interview works

### Resume setup

The frontend uploads `resume`, `role`, and `difficulty` to the backend. The
backend checks the role, difficulty, and PDF signature, then asks the selected
LLM for a `ResumeBlueprint`:

- Candidate name, target role, and summary
- Claimed projects, stated metrics, and technologies
- Potential weak spots to validate
- Four to five targeted interview probes

Gemini and Vertex can receive the PDF as a document. The Groq path extracts
selectable PDF text with `pypdf`; scanned/image-only resumes need an OCR text
layer to work reliably with that path.

### Streaming one spoken turn

1. The browser sends a candidate answer as text over the WebSocket.
2. The backend builds a prompt from the resume blueprint, transcript, stage,
   and difficulty.
3. The selected LLM streams JSONL sentence data (text, emotion, pose).
4. A bounded async queue allows generation and Cartesia speech synthesis to
   overlap.
5. The backend sends each sentence with audio and phoneme timing data.
6. The browser plays the PCM audio and maps the phonemes to avatar mouth shapes.
7. The backend records the assistant response and publishes the updated stage.

The browser's Web Speech API is used for candidate input where supported.
Browser support varies; the text input is the fallback.

### Structured scorecard

The evaluation response is validated before it reaches the UI:

| Scorecard field | Meaning |
|---|---|
| Overall score | Integer from 0 to 100 |
| Hiring signal | Strong Hire, Hire, Lean Hire, Lean No Hire, or No Hire |
| Technical depth | Quality and correctness of technical explanations |
| Communication | Clarity and structure of answers |
| Problem solving | Reasoning and approach shown in answers |
| Resume alignment | Evidence supporting the resume's claims |
| Strengths / red flags | Concise evidence-based observations |
| Question breakdown | Question, answer summary, critique, and score |

Scores are generated by an LLM and are not a validated hiring instrument.

## 🔌 API and WebSocket

### REST endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/` | Service name and health route |
| `GET` | `/api/health` | Health check |
| `POST` | `/api/interview/start` | Multipart PDF upload, role, and difficulty; creates the resume blueprint and session |
| `POST` | `/api/interview/{session_id}/evaluate` | Evaluates the session and returns a scorecard |

### WebSocket

Connect to `/ws/interview/{session_id}`. Each client message is a JSON object:

```jsonl
{"type":"start_greeting"}
{"type":"user_answer","text":"I used a queue to decouple these services."}
{"type":"user_answer","text":"Let me finish the thought.","tentative":true}
{"type":"interrupt"}
{"type":"silence_nudge","level":1}
```

Supported client message types are `start_greeting`, `user_answer`,
`interrupt`, and `silence_nudge` (level `1` or `2`). The server sends
`state`, `sentence`, `turn_done`, `turn_hold`, `turn_committed`, and `error`
events. A spoken sentence frame looks like:

```json
{
  "type": "sentence",
  "turn_id": "turn-identifier",
  "text": "Tell me more about how you measured that improvement.",
  "emotion": "thinking",
  "pose": "probing",
  "audio_base64": "<encoded PCM audio>",
  "sample_rate": 44100,
  "phonemes": []
}
```

Actual emotion and pose values are restricted by the backend schemas. A
tentative answer is committed only when the model starts responding; otherwise
the server can send `turn_hold` and leave it uncommitted.

## ✅ Test and verify

**Provider selection and outage failover** — local unit tests; no provider
call required:

```powershell
Set-Location 'C:\path\to\talkCharv3\backend'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**Frontend lint and production build:**

```powershell
Set-Location 'C:\path\to\talkCharv3\frontend'
npm run lint
npm run build
```

**Live end-to-end smoke test** — requires working LLM and Cartesia credentials
and makes live provider requests, which may consume account quota:

```powershell
Set-Location 'C:\path\to\talkCharv3'
backend\.venv\Scripts\python.exe backend\tests\smoke_test.py
```

The smoke test exercises PDF parsing, the interview WebSocket, voice output,
and scorecard evaluation. The tests do not replace manual browser testing.

## 🔐 Privacy, safety, and current limits

- **Provider traffic:** resumes, answers, and transcript context are sent to
  the primary LLM provider and may be sent to a configured backup during a
  transient outage. Interviewer sentence text is sent to Cartesia for speech
  synthesis.
- **Debug logs:** when enabled, JSONL debug logs can contain transcript text.
  Audio Base64 is omitted from logs. Set `ENABLE_DEBUG_LOGS=false` for local
  privacy and handle any existing logs according to your data policy.
- **Secrets:** API keys belong in the backend environment only. Do not commit
  keys or include them in screenshots, logs, or `VITE_*` settings.
- **Session storage:** sessions are in memory and disappear when the backend
  restarts. Multiple backend workers would need shared persistence.
- **Demo, not production:** authentication, authorization, rate limiting,
  durable storage, restricted CORS, upload limits, retention controls, and
  human evaluation of score quality should be addressed before public use.
- **Speech recognition:** depends on the browser. Use Chrome/Edge on localhost
  and allow microphone access, or type answers instead.

## 🎤 Talking points

### A 30-second project explanation

> “TalkChar is a resume-aware AI interview practice app. A FastAPI backend
> extracts a structured blueprint from a candidate's resume. During the live
> interview it streams question sentences over WebSocket, synthesizes them
> with Cartesia, and sends audio plus phoneme timings to a React avatar. At the
> end, the transcript is evaluated against a typed rubric and shown as an
> exportable scorecard.”

### Engineering choices worth explaining

- **REST + WebSocket:** REST handles setup and evaluation; WebSocket supports
  the ongoing bidirectional interview.
- **Sentence streaming + bounded queue:** lets speech begin before the full
  response is ready while preventing unbounded TTS backlog.
- **Typed contracts:** Pydantic validates LLM-generated resume and scorecard
  structures before the UI consumes them.
- **Provider adapters:** the same application can use Gemini, Groq, or
  optional Vertex AI, with explicit provider selection.
- **Honest tradeoff:** sessions are currently in memory. Durable shared
  storage is needed for restart recovery and multi-worker deployment.

## 🧯 Troubleshooting

| Symptom | Check this |
|---|---|
| `No LLM provider configured` | Confirm a provider key is in `backend/.env`, then restart the backend. |
| ADC or Vertex error | `auto` may have selected Vertex because a real project is set. For the Gemini API, leave `GOOGLE_CLOUD_PROJECT` blank and use `GEMINI_API_KEY`. |
| Gemini reports `503 UNAVAILABLE` | With `LLM_PROVIDER=auto` and both keys configured, TalkChar tries Groq once for resume parsing, interview turns, and evaluation. Check Render logs for a fallback warning; Groq needs selectable PDF text. |
| Model unavailable | Check that the selected model ID is available to your account and region; update its model setting. Permanent model/configuration errors do not trigger failover. |
| Groq cannot parse a resume | The PDF may be scanned. Use a text-based PDF or an OCR version. |
| Browser cannot connect | Check that the backend is running at port `8000` and the frontend URLs are correct. |
| WebSocket session not found | The backend may have restarted, clearing its in-memory sessions. Start a new interview. |
| Microphone does not work | Allow microphone access in Chrome/Edge on localhost, or use typed answers. |
| No audio | Check browser audio output/autoplay and review the backend provider error. |

## 🌱 Next improvements

Potential next steps: durable session storage, authentication and authorization,
restricted CORS and upload limits, explicit retention/deletion controls,
provider budgets, broader browser tests, and evaluation quality checks using
human-reviewed examples.

---

<p align="center">
  <strong>Built to make interview practice feel more like a conversation—and to make the engineering behind it easy to understand.</strong>
</p>
