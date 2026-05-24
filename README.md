# Voice Agent SQL MVP

Executive healthcare analytics console with a LangGraph SQL agent, BigQuery integration, and voice-to-voice Q&A.

## Features

- **SQL Agent**: Understands business questions, selects schema context, generates SQL, validates with dry-run, executes safely, and returns executive summaries.
- **Voice-to-Voice**: Record a question via microphone, transcribe with Google STT, run the SQL agent, and hear the answer via Google TTS.
- **Executive UI**: Next.js dashboard with health indicators, KPI cards, SQL transparency, and results table.

## Prerequisites

- Python 3.11+
- Node.js 18+
- GCP project with BigQuery dataset and healthcare table loaded
- Service account with BigQuery, Vertex AI, Speech-to-Text, and Text-to-Speech access

## Setup

1. Copy environment template:

```bash
cp .env.example .env
```

2. Place your service account key at `./service_account.json` and update `.env`.

3. Upload healthcare data (if not already loaded):

```bash
pip install -r requirements.txt
python scripts/upload_healthcare_to_bigquery.py
```

## Run Backend

From project root:

```bash
pip install -r requirements.txt
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```

API docs: http://localhost:8000/docs

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Service health and connectivity |
| GET | `/api/schema` | BigQuery table schema |
| POST | `/api/query` | Text question → SQL agent answer |
| POST | `/api/voice/query` | Audio upload → transcript + answer + TTS audio |

## Tests

```bash
pytest
```

## Architecture

```
User → Next.js UI → FastAPI → LangGraph Agent → BigQuery
                              ↘ Google STT/TTS (voice flow)
```

The LangGraph workflow:

1. Load schema context
2. Understand question intent
3. Generate SQL
4. Validate (read-only + dry-run)
5. Execute with row/byte limits
6. Format business answer
