from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.schemas import PlaceSuggestion, TripRequest, TripResponse
from app.services.itinerary import generate_itinerary
from app.services.places import PlacesServiceError, get_place_suggestions

app = FastAPI(title="Trip Buddy API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    messages = [_format_validation_error(error) for error in exc.errors()]
    return JSONResponse(
        status_code=422,
        content={
            "message": messages[0] if messages else "Check your trip details.",
            "errors": messages,
        },
    )


def _format_validation_error(error: dict) -> str:
    error_type = str(error.get("type", ""))
    location = tuple(error.get("loc", ()))
    field = location[-1] if location else None

    if error_type == "missing":
        labels = {
            "destination": "Destination",
            "startDate": "Start date",
            "endDate": "End date",
            "travelers": "Traveler count",
        }
        return f"{labels.get(field, 'A required field')} is required."

    if field == "destination":
        return "Destination is required."

    if field == "startDate":
        return "Start date must be a valid date."

    if field == "endDate":
        return "End date must be a valid date."

    if field == "travelers":
        return "Traveler count must be between 1 and 20."

    message = str(error.get("msg", "Check your trip details."))
    return message.replace("Value error, ", "", 1)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/places/autocomplete", response_model=list[PlaceSuggestion])
def autocomplete_places(
    input: str = Query(..., min_length=2, max_length=120),
) -> list[PlaceSuggestion]:
    try:
        return get_place_suggestions(input)
    except PlacesServiceError as exc:
        raise HTTPException(
            status_code=503,
            detail="Destination search is temporarily unavailable.",
        ) from exc


@app.post("/api/trips/generate", response_model=TripResponse)
def generate_trip(request: TripRequest) -> TripResponse:
    return generate_itinerary(request)
