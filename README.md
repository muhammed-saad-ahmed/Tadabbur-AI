<p align="center">
  <img src="assets/screenshot-graph.png" alt="Tadabbur AI showing its sidebar, settings and a graph of y = x^3 - 3x" width="100%">
</p>

<h1 align="center">Tadabbur AI</h1>

<p align="center">
  <b>Deeper than the surface</b><br>
  A free AI study tutor for Pakistan Boards, Cambridge O/A Levels and SAT students
</p>

<p align="center">
  <a href="https://tadabbur-ai.streamlit.app/"><img src="https://img.shields.io/badge/Live_App-Open-2ea44f?style=for-the-badge" alt="Open the live app"></a>
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11">
  <img src="https://img.shields.io/badge/Built_with-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Built with Streamlit">
</p>

---

## Contents

[About](#about) · [Features](#features) · [See it in action](#see-it-in-action) · [Coverage](#coverage) · [How it works](#how-it-works) · [Limitations](#limitations) · [Getting started](#getting-started) · [Creator](#creator)

## About

Finding an answer is easy. Understanding it is harder, and not every student can afford a tutor.

I built Tadabbur AI as a voluntary project, on a **$0 budget** using free tools, to help students learn the concept behind the answer. *Tadabbur* means deep reflection.

## Features

| Feature | What you can do |
|---|---|
| **AI tutoring** | Get step-by-step, balanced or quick explanations |
| **Image and PDF questions** | Upload JPG, PNG, WEBP or PDF files |
| **Graphs** | See mathematical functions and data charts |
| **Guided learning** | Ask for a simpler explanation, an example, a quiz or revision notes |
| **Languages** | English, Urdu, Roman Urdu, Arabic and more |
| **Study tools** | Topic library, bookmarks and chat list for the current session |

## See it in action

A student asks Tadabbur AI to plot y = x³ − 3x. It explains the intercepts, symmetry and turning points, then draws the graph shown at the top.

<p align="center">
  <img src="assets/screenshot-explanation.png" alt="Tadabbur AI explaining the features of y = x^3 - 3x step by step" width="100%">
</p>

## Coverage

| Programme | Details |
|---|---|
| **Pakistan Boards** | Sindh, Punjab, Federal, Balochistan, KPK, AJK (classes 9 to 12) |
| **Cambridge** | O/A Levels |
| **Board subjects** | Physics, Chemistry, Biology, Mathematics, Computer Science |
| **SAT** | Reading & Writing and Math, with domain selection |

## How it works

```mermaid
flowchart LR
    A[Question, image or PDF] --> B[File processing]
    B --> C[AI model via Groq]
    C --> D[Explanation]
    C --> E[Graph engine]
```

- **Interface:** Streamlit
- **AI model:** Qwen 3.8 27B through the Groq API
- **Graphs:** Plotly and NumPy
- **Files:** Pillow, pypdf and PyMuPDF
- **Safety:** graph expressions are validated before they are evaluated
- **Testing:** pytest, with a GitHub Actions workflow

## Limitations

Tadabbur AI runs on free resources, so it has real limits:

- **Usage limits:** after a long answer, you may need to wait about a minute. All users share the same limit.
- **Answer length:** answers are kept short (up to 950 output tokens).
- **Uploads:** up to 10 files of 20 MB each. Only the first 3 images or PDF pages are sent as pictures, and PDF text is read from the first 12 pages.
- **Memory:** only the last 6 messages are used as context.
- **No saved history:** chats and bookmarks are lost when the page is refreshed.
- **Accuracy:** AI can be wrong. Check important answers with your book or teacher.

This project does not claim access to official board or SAT question banks.

## Getting started

```bash
git clone https://github.com/muhammed-saad-ahmed/Tadabbur-AI.git
cd Tadabbur-AI
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add your own free Groq API key to `GROQ_API_KEY` in `.env`, then run:

```bash
streamlit run app.py
```

**Deploying:** on Streamlit Community Cloud, select `app.py` and add `GROQ_API_KEY` under **App settings → Secrets**. Never commit your key.

**Running tests:**

```bash
python -m pytest -q
```

## Creator

Created and developed by **Muhammad Saad Ahmed**.
