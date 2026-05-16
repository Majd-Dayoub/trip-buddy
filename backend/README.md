# Trip Buddy Backend

FastAPI backend for generating trip itineraries.

## Environment

Create `backend/.env` for local Google API access:

```env
GEMINI_API_KEY=your_gemini_key
GOOGLE_PLACES_API_KEY=your_places_key
GEMINI_MODEL=gemini-2.5-flash
```

`GEMINI_MODEL` is optional. If the Gemini key is missing or Gemini returns an
invalid response, the backend falls back to the deterministic local generator.

## Run Locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API will be available at:

```text
http://localhost:8000
```

## Endpoints

- `GET /health`
- `GET /api/places/autocomplete?input=Paris`
- `POST /api/trips/generate`

Trip generation uses Gemini when `GEMINI_API_KEY` is configured and keeps the
deterministic fallback for local development or provider failures.
