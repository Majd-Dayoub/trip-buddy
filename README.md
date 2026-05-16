# Trip Buddy

Trip Buddy is a simple AI-powered trip planner MVP.

Users enter a destination, travel dates, and number of travelers. The app returns a day-by-day itinerary.

## Project Structure

```text
backend/   FastAPI API
frontend/  Next.js app
```

## Run Backend

Create `backend/.env` first if you want Google-powered itinerary generation
and destination autocomplete:

```env
GEMINI_API_KEY=your_gemini_key
GOOGLE_PLACES_API_KEY=your_places_key
GEMINI_MODEL=gemini-2.5-flash
```

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:3000
```

## MVP Notes

- No accounts
- No database yet
- No saved trips yet
- Gemini powers itinerary generation when configured
- Google Places powers destination autocomplete when configured
- Backend keeps a deterministic itinerary fallback for local development or API failures
