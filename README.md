# VBCUA - Voice-Based Concept Understanding Analyser

VBCUA is an AI-powered educational application that evaluates students' conceptual understanding through spoken answers.

## Features

- Student registration and login
- Voice recording and audio upload
- Speech-to-text using OpenAI Whisper
- AI answer evaluation using Google Gemini
- Semantic similarity using Sentence-BERT
- Speech fluency analysis using Librosa
- Performance scores and visualizations
- Personalized learning guidance
- PDF report generation
- Analysis history using SQLite

## Technology Stack

Python, Streamlit, FastAPI, OpenAI Whisper, Google Gemini, Sentence-Transformers, Librosa, SQLite and ReportLab.

## Installation

Python 3.11 or compatible version is recommended.

Clone the repository:

```bash
git clone https://github.com/BSPNAIDU/Voice-Base-Concept-Analyser.git
cd Voice-Base-Concept-Analyser
```

Create virtual environment:

```bash
python -m venv venv
```

Activate on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Install FFmpeg and ensure it is available in PATH for Whisper.

## API Configuration

Copy `.env.example` to `.env` and add your own Gemini API key:

```env
GEMINI_API_KEY=your_actual_api_key
```

Gemini-based evaluation requires a valid API key. Never upload your real `.env` file or API key.

## Run the Application

Open two terminals from the project directory.

Terminal 1 - Backend:

```powershell
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000
```

Terminal 2 - Frontend:

```powershell
python -m streamlit run frontend/app.py
```

Open the Streamlit URL displayed in the terminal, usually http://localhost:8501.

## Workflow

1. Register or log in.
2. Select a learning topic.
3. Record or upload a spoken answer.
4. Click Analyse.
5. Whisper converts speech into text.
6. Gemini evaluates conceptual understanding.
7. Semantic and audio analysis calculate performance scores.
8. View feedback, graphs and personalized learning guidance.
9. Generate a PDF report.

## Privacy

API keys, local databases, uploaded audio and generated reports must remain private and are excluded from Git.
