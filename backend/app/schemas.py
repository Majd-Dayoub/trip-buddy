from datetime import date

from pydantic import BaseModel, Field, field_validator, model_validator


class TripRequest(BaseModel):
    destination: str = Field(..., min_length=1, max_length=120)
    startDate: date
    endDate: date
    travelers: int = Field(..., ge=1, le=20)

    @field_validator("destination")
    @classmethod
    def clean_destination(cls, value: str) -> str:
        cleaned = " ".join(value.strip().split())
        if len(cleaned) < 2:
            raise ValueError("Destination is required.")
        return cleaned

    @model_validator(mode="after")
    def validate_dates(self) -> "TripRequest":
        today = date.today()

        if self.startDate < today:
            raise ValueError("Start date cannot be in the past.")

        if self.endDate < today:
            raise ValueError("End date cannot be in the past.")

        if self.endDate <= self.startDate:
            raise ValueError("End date must be after the start date.")

        trip_length = (self.endDate - self.startDate).days + 1
        if trip_length > 14:
            raise ValueError("Trips longer than 14 days are not supported in the MVP.")

        return self


class ItineraryDay(BaseModel):
    dayNumber: int
    date: date
    summary: str
    morning: str
    afternoon: str
    evening: str
    notes: str


class TripResponse(BaseModel):
    title: str
    destination: str
    startDate: date
    endDate: date
    travelers: int
    days: list[ItineraryDay]


class PlaceSuggestion(BaseModel):
    placeId: str
    label: str
