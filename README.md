# Tadabbur AI

### Deeper than the surface · Conceptual learning with visual explanations

**Created & developed by Muhammad Saad Ahmed**

Tadabbur AI is an AI-powered educational application built to help students understand concepts rather than simply collect answers. It combines conversational tutoring, image/PDF question understanding, mathematical visualisation and guided follow-up learning.

## Product philosophy

**Ask → Understand → Visualize → Explore**

The aim is to make difficult ideas approachable through clear explanations, step-by-step reasoning, examples and visual learning.

## Preserved learning coverage

- Pakistan Boards: Sindh, Punjab, Federal, Balochistan, KPK, AJK, Cambridge O/A Levels and All Boards.
- Subjects: Physics, Chemistry, Biology, Mathematics and Computer Science.
- SAT: Reading & Writing, Math and the supported SAT domains.
- Answer languages and explanation styles.
- Text questions, JPG/JPEG/PNG/WEBP images and PDFs.
- Markdown and LaTeX answers, mathematical function graphs and data charts.
- Recent conversation context and local greetings/creator responses.

## New engineering improvements

- Modular separation for AI requests, prompts, response parsing, graphing and file processing.
- Safer AST-based mathematical expression validation (no unrestricted Python expression evaluation).
- Bounded graph input validation and robust malformed-graph handling.
- Image verification, resizing and compression before API submission.
- PDF text extraction plus page rendering for scanned/visual material.
- Streamlit secrets + environment variable support for API credentials.
- Clearer provider error messages and one bounded rate-limit retry.
- Context length controls and session-only usage indicator (not represented as a global quota).
- Learning follow-ups: simpler explanation, another example, quick quiz and revision notes.
- Pytest suite and GitHub Actions CI.

## Technology

Python · Streamlit · Groq API · Qwen model · Plotly · NumPy · Pillow · PyMuPDF · pypdf · pytest

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create your local environment file by copying `.env.example` to `.env`:

```powershell
# Windows PowerShell
Copy-Item .env.example .env
```

Open `.env` and replace `PASTE_YOUR_GROQ_API_KEY_HERE` with your own Groq key.
The `.env` file is excluded by `.gitignore`; it must never be committed or uploaded.

Then run:

```bash
streamlit run app.py
```

Never commit `.env` or `.streamlit/secrets.toml`.

## Streamlit Community Cloud

1. Push this project to a GitHub repository.
2. Select `app.py` as the main file.
3. Open **App settings → Secrets** and add the following TOML (replace the placeholder privately):

   ```toml
   GROQ_API_KEY = "paste_your_actual_key_here"
   ```

4. Save the secret and deploy using the free Community Cloud tier, subject to its current usage limits.

The key is read from Streamlit Secrets in production and from `.env` during local development. It is not displayed in the app interface or stored in the repository source code.

The application also tries to load the existing repository logo from the original public GitHub asset URL. A local SVG mark is included as a fallback if the remote logo is unavailable.

## Tests

```bash
pytest -q
```

Tests mock no paid API calls and do not require a Groq key. GitHub Actions runs the same test suite on pushes and pull requests.

## Important limitations

- Groq model availability, vision support and free-tier quotas are controlled by the provider and can change. Set `TADABBUR_MODEL` if the configured model is no longer available on your account.
- The usage indicator is per Streamlit session; it is not a secure global daily quota.
- PDF visual understanding is limited to the first 12 pages per upload and the first 3 image payloads are sent in one model request.
- This project does not claim access to official board or SAT question databases.

## Architecture

```text
app.py
├── core/ai_client.py        Groq client, local replies and request handling
├── core/prompts.py          Curriculum-aware tutor instructions
├── core/file_processor.py   Image/PDF validation and preprocessing
├── core/response_parser.py  Markdown answer + optional graph parsing
└── core/graph_engine.py     Safe graph validation and Plotly rendering

tests/                       Automated regression tests
.github/workflows/tests.yml  CI test workflow
```

## License

No license has been specified in the upstream repository. Add a license only after choosing the terms under which you want others to reuse the project.
