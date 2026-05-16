import json
import logging
from datetime import date, timedelta
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from app.config import get_settings
from app.schemas import ItineraryDay, TripRequest, TripResponse

REQUEST_TIMEOUT_SECONDS = 30
logger = logging.getLogger(__name__)


def generate_itinerary(request: TripRequest) -> TripResponse:
    settings = get_settings()
    if settings.gemini_api_key:
        try:
            return _generate_with_gemini(request, settings.gemini_api_key, settings.gemini_model)
        except GeminiServiceError as exc:
            logger.warning("Gemini itinerary generation failed: %s", exc)

    logger.info("Using fallback itinerary generator.")
    return generate_fallback_itinerary(request)


def generate_fallback_itinerary(request: TripRequest) -> TripResponse:
    """Generate the fallback itinerary response.

    This deterministic generator keeps the product usable before an external AI
    provider is connected or when the provider is unavailable.
    """
    total_days = (request.endDate - request.startDate).days + 1

    days = [
        _build_day(
            destination=request.destination,
            day_number=index + 1,
            date=request.startDate + timedelta(days=index),
            total_days=total_days,
            travelers=request.travelers,
        )
        for index in range(total_days)
    ]

    return TripResponse(
        title=f"{total_days}-Day {request.destination} Itinerary",
        destination=request.destination,
        startDate=request.startDate,
        endDate=request.endDate,
        travelers=request.travelers,
        days=days,
    )


class GeminiServiceError(RuntimeError):
    pass


def _generate_with_gemini(
    request: TripRequest, api_key: str, model: str
) -> TripResponse:
    encoded_key = quote(api_key, safe="")
    endpoint = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={encoded_key}"
    )
    total_days = (request.endDate - request.startDate).days + 1

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": (
                            "Create a practical travel itinerary as JSON only. "
                            "Keep the exact dates and day count. Use concise, specific, "
                            "friendly activities suitable for real travelers.\n\n"
                            f"Destination: {request.destination}\n"
                            f"Start date: {request.startDate.isoformat()}\n"
                            f"End date: {request.endDate.isoformat()}\n"
                            f"Travelers: {request.travelers}\n"
                            f"Number of days: {total_days}\n"
                        )
                    }
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0.7,
            "responseMimeType": "application/json",
            "responseSchema": _trip_response_schema(),
        },
    }

    request_object = Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request_object, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise GeminiServiceError(_read_http_error(exc)) from exc
    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise GeminiServiceError("Gemini is unavailable.") from exc

    try:
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        generated = json.loads(text)
        normalized = _normalize_generated_itinerary(generated, request)
        return TripResponse.model_validate(normalized)
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise GeminiServiceError("Gemini returned an invalid itinerary.") from exc


def _read_http_error(exc: HTTPError) -> str:
    try:
        payload = json.loads(exc.read().decode("utf-8"))
        message = payload.get("error", {}).get("message")
        if message:
            return f"Gemini request failed: {message}"
    except (json.JSONDecodeError, UnicodeDecodeError):
        pass

    return f"Gemini request failed with status {exc.code}."


def _normalize_generated_itinerary(
    generated: dict, request: TripRequest
) -> dict:
    total_days = (request.endDate - request.startDate).days + 1
    days = generated.get("days")
    if not isinstance(days, list) or len(days) != total_days:
        raise ValueError("Gemini returned the wrong number of days.")

    normalized_days = []
    for index, day_data in enumerate(days):
        current_date = request.startDate + timedelta(days=index)
        normalized_days.append(
            {
                "dayNumber": index + 1,
                "date": current_date.isoformat(),
                "summary": _text_value(day_data, "summary"),
                "morning": _text_value(day_data, "morning"),
                "afternoon": _text_value(day_data, "afternoon"),
                "evening": _text_value(day_data, "evening"),
                "notes": _text_value(day_data, "notes"),
            }
        )

    return {
        "title": _text_value(
            generated,
            "title",
            fallback=f"{total_days}-Day {request.destination} Itinerary",
        ),
        "destination": request.destination,
        "startDate": request.startDate.isoformat(),
        "endDate": request.endDate.isoformat(),
        "travelers": request.travelers,
        "days": normalized_days,
    }


def _text_value(source: dict, key: str, fallback: str | None = None) -> str:
    value = source.get(key) if isinstance(source, dict) else None
    if isinstance(value, str) and value.strip():
        return " ".join(value.strip().split())
    if fallback is not None:
        return fallback
    raise ValueError(f"Missing generated value: {key}")


def _trip_response_schema() -> dict:
    string_field = {"type": "STRING"}
    return {
        "type": "OBJECT",
        "properties": {
            "title": string_field,
            "days": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "summary": string_field,
                        "morning": string_field,
                        "afternoon": string_field,
                        "evening": string_field,
                        "notes": string_field,
                    },
                    "required": [
                        "summary",
                        "morning",
                        "afternoon",
                        "evening",
                        "notes",
                    ],
                    "propertyOrdering": [
                        "summary",
                        "morning",
                        "afternoon",
                        "evening",
                        "notes",
                    ],
                },
            },
        },
        "required": ["title", "days"],
        "propertyOrdering": ["title", "days"],
    }


def _build_day(
    destination: str,
    day_number: int,
    date: date,
    total_days: int,
    travelers: int,
) -> ItineraryDay:
    if day_number == 1:
        return ItineraryDay(
            dayNumber=day_number,
            date=date,
            summary="Arrival, orientation, and an easy first look",
            morning=f"Arrive in {destination}, get settled, and take time to reset from travel.",
            afternoon=f"Explore a central neighborhood in {destination} at a relaxed pace.",
            evening="Choose a convenient dinner spot near where you are staying.",
            notes="Keep the first day flexible in case of travel delays or low energy.",
        )

    if day_number == total_days and total_days > 1:
        return ItineraryDay(
            dayNumber=day_number,
            date=date,
            summary="Final highlights and departure buffer",
            morning=f"Visit one last must-see area or viewpoint in {destination}.",
            afternoon="Leave room for checkout, luggage, shopping, or travel to the airport or station.",
            evening="Depart or enjoy a simple final meal if your schedule allows.",
            notes="Avoid tight bookings on the final day so the trip ends smoothly.",
        )

    themes = [
        "Major landmarks and classic sights",
        "Local neighborhoods and food",
        "Culture, museums, and slower exploration",
        "Parks, scenic walks, and hidden corners",
    ]
    theme = themes[(day_number - 2) % len(themes)]
    group_note = (
        "Build in extra transition time for the group."
        if travelers >= 4
        else "This pacing should work well without making the day feel packed."
    )

    return ItineraryDay(
        dayNumber=day_number,
        date=date,
        summary=theme,
        morning=f"Start with a well-known attraction or district in {destination}.",
        afternoon=f"Plan a second activity nearby, then pause for coffee, snacks, or a short rest.",
        evening=f"End the day with dinner and a walk through a lively part of {destination}.",
        notes=group_note,
    )
