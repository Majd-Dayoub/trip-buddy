import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.config import get_settings
from app.schemas import PlaceSuggestion

PLACES_AUTOCOMPLETE_URL = "https://places.googleapis.com/v1/places:autocomplete"
REQUEST_TIMEOUT_SECONDS = 8


class PlacesServiceError(RuntimeError):
    pass


def get_place_suggestions(search_text: str) -> list[PlaceSuggestion]:
    settings = get_settings()
    if not settings.google_places_api_key:
        raise PlacesServiceError("Google Places API key is not configured.")

    cleaned_search_text = " ".join(search_text.strip().split())
    if len(cleaned_search_text) < 2:
        return []

    payload = {
        "input": cleaned_search_text,
        "includeQueryPredictions": False,
        "languageCode": "en",
    }

    request = Request(
        PLACES_AUTOCOMPLETE_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "X-Goog-Api-Key": settings.google_places_api_key,
            "X-Goog-FieldMask": (
                "suggestions.placePrediction.placeId,"
                "suggestions.placePrediction.text.text"
            ),
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise PlacesServiceError("Places autocomplete request failed.") from exc
    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise PlacesServiceError("Places autocomplete is unavailable.") from exc

    suggestions: list[PlaceSuggestion] = []
    for suggestion in data.get("suggestions", []):
        prediction = suggestion.get("placePrediction")
        if not prediction:
            continue

        place_id = prediction.get("placeId")
        label = prediction.get("text", {}).get("text")
        if place_id and label:
            suggestions.append(PlaceSuggestion(placeId=place_id, label=label))

    return suggestions
