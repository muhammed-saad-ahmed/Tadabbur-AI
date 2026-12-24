# Tadabbur AI

**Deeper than the surface · Conceptual learning with visual explanations**  
Created & developed by Muhammad Saad Ahmed.

Tadabbur AI helps students understand concepts rather than simply collect answers. It combines conversational tutoring, image/PDF question understanding, mathematical visualisation and guided follow-up learning.

## Preserved learning coverage
- Pakistan Boards: Sindh, Punjab, Federal, Balochistan, KPK, AJK, Cambridge O/A Levels and All Boards.
- Subjects: Physics, Chemistry, Biology, Mathematics and Computer Science.
- SAT: Reading & Writing, Math and supported SAT domains.
- Answer languages and explanation styles.
- Text questions, JPG/JPEG/PNG/WEBP images and PDFs.
- Markdown and LaTeX answers, mathematical function graphs and data charts.
- Recent conversation context and local greetings/creator responses.

## Interface refresh
- Dark navy theme with sidebar logo, Chats, Library, Bookmarks and Settings (chats and bookmarks last for the session).
- Sidebar logo: `assets/tadabbur-logo-sidebar.png`.
- Central oversized logo removed and replaced with a clean learning welcome screen.
- Quick-start prompts for concept learning, subject exploration and problem solving.
- Existing chat, learning context, file upload, graph and follow-up flows retained.

## Engineering
- Modular AI client, prompts, response parsing, graph engine and file processing.
- AST-based mathematical expression validation; no unrestricted Python expression evaluation.
- Bounded graph inputs and malformed-graph handling.
- Image validation, resizing and compression before API submission.
- PDF text extraction plus page rendering for scanned/visual material.
- Streamlit Secrets + environment variable support for API credentials.
- Provider error handling that distinguishes Groq rate-limit responses and displays available reset information.
- Output-token and chat-history budgets (see Usage limits).
- Session-only usage indicator (not a global quota), pytest suite and GitHub Actions CI.

## Run locally (Windows)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env
```
Open `.env` and add your own Groq API key to `GROQ_API_KEY`. The `.env` file is ignored by Git and must never be committed.

Then run:
```powershell
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Push the project to your GitHub repository.
2. Select `app.py` as the main file.
3. Open **App settings → Secrets** and add:
```toml
GROQ_API_KEY = "your_actual_key_here"
```
4. Save and redeploy. Streamlit will rebuild from the GitHub branch.

Never commit `.env` or `.streamlit/secrets.toml`. API keys are not shown in the app UI or stored in source code.

## Tests
```powershell
python -m pytest -q
```
Tests do not require a real API key and do not make paid API calls.

## Important notes
- Groq model availability, vision support and free-tier quotas are controlled by the provider and may change. A `429` response means a provider usage limit was reached; it does not by itself mean the API key is invalid. The app now shows the provider's limit details and reset information when available. Check your Groq Console → Limits for the account's current quotas.
- Local `.env` is used for local development. Streamlit Community Cloud uses App settings → Secrets; changing `.env` on your computer does not update the hosted app.
- The usage indicator is per Streamlit session, not a secure global daily quota.
- PDF visual understanding is limited to the first 12 pages per upload; up to 3 image payloads are sent in one model request.
- The project does not claim access to official board or SAT question databases.

## Usage limits (read this)
- The app asks Groq for at most **950 output tokens** per answer (about 600-700 English words; the tutor aims for under 450). Other languages may fit less text.
- On the current plan, `qwen/qwen3.8-27b` allows **1,000 output tokens per minute**. After a long answer, wait about a minute before the next question.
- The limit belongs to the Groq account, so everyone using the same key shares it.
- Daily and input limits (large images or PDFs) also apply. See Groq Console → Limits for your exact numbers.
- On a higher plan, add `TADABBUR_MAX_TOKENS=2048` to `.env` (or Streamlit Secrets as an environment value).
- Chats and bookmarks are lost when the page is refreshed.

## About the creator
**Muhammad Saad Ahmed** created and developed Tadabbur AI to help students understand concepts, not just collect answers. Its idea: *Deeper than the surface*.

## Limits
- Answers: up to 950 output tokens (the prompt asks for under 450 words). The Groq plan this was set up on allows 1,000 output tokens per minute, so wait about a minute after a long answer. Other limits also apply; see Groq Console → Limits.
- Uploads: up to 10 files per message, 20 MB each. Only the first 3 images or PDF pages are sent as pictures. PDF text is read from the first 12 pages (12,000 characters per file).
- Memory: the last 6 messages are sent to the AI.
- Chats and bookmarks are lost when the page is refreshed.
- AI answers can be wrong. Check important maths and science answers with your book or teacher.
