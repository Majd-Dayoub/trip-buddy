"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";

type ItineraryDay = {
  dayNumber: number;
  date: string;
  summary: string;
  morning: string;
  afternoon: string;
  evening: string;
  notes: string;
};

type TripResponse = {
  title: string;
  destination: string;
  startDate: string;
  endDate: string;
  travelers: number;
  days: ItineraryDay[];
};

type ApiErrorResponse = {
  message?: string;
  detail?: string;
  errors?: string[];
};

type PlaceSuggestion = {
  placeId: string;
  label: string;
};

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function Home() {
  const today = useMemo(() => toDateInputValue(new Date()), []);
  const [destination, setDestination] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [travelers, setTravelers] = useState(2);
  const [trip, setTrip] = useState<TripResponse | null>(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [selectedDestination, setSelectedDestination] = useState("");
  const [destinationSuggestions, setDestinationSuggestions] = useState<
    PlaceSuggestion[]
  >([]);
  const [isSearchingDestinations, setIsSearchingDestinations] = useState(false);
  const endDateMin = useMemo(
    () => (startDate ? addDays(startDate, 1) : today),
    [startDate, today],
  );

  const canSubmit = useMemo(() => {
    return (
      destination.trim().length >= 2 &&
      startDate >= today &&
      endDate >= endDateMin &&
      travelers >= 1 &&
      travelers <= 20
    );
  }, [destination, endDate, endDateMin, startDate, today, travelers]);

  useEffect(() => {
    const searchText = destination.trim();
    if (searchText.length < 2) {
      setDestinationSuggestions([]);
      setIsSearchingDestinations(false);
      return;
    }

    if (searchText === selectedDestination) {
      setDestinationSuggestions([]);
      setIsSearchingDestinations(false);
      return;
    }

    const controller = new AbortController();
    const timeoutId = window.setTimeout(async () => {
      setIsSearchingDestinations(true);
      try {
        const params = new URLSearchParams({ input: searchText });
        const response = await fetch(
          `${API_BASE_URL}/api/places/autocomplete?${params.toString()}`,
          { signal: controller.signal },
        );

        if (!response.ok) {
          setDestinationSuggestions([]);
          return;
        }

        const data = (await response.json()) as PlaceSuggestion[];
        setDestinationSuggestions(data);
      } catch (caughtError) {
        if (!(caughtError instanceof DOMException)) {
          setDestinationSuggestions([]);
        }
      } finally {
        if (!controller.signal.aborted) {
          setIsSearchingDestinations(false);
        }
      }
    }, 250);

    return () => {
      window.clearTimeout(timeoutId);
      controller.abort();
    };
  }, [destination, selectedDestination]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setTrip(null);

    if (!canSubmit) {
      setError("Add a destination, dates, and at least one traveler.");
      return;
    }

    if (startDate < today) {
      setError("Start date cannot be in the past.");
      return;
    }

    if (endDate < today) {
      setError("End date cannot be in the past.");
      return;
    }

    if (endDate <= startDate) {
      setError("End date must be after the start date.");
      return;
    }

    if (travelers > 20) {
      setError("Traveler count must be between 1 and 20.");
      return;
    }

    setIsLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/api/trips/generate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          destination,
          startDate,
          endDate,
          travelers,
        }),
      });

      if (!response.ok) {
        const errorMessage = await readApiError(response);
        throw new Error(errorMessage);
      }

      const data = (await response.json()) as TripResponse;
      setTrip(data);
    } catch (caughtError) {
      setError(
        caughtError instanceof Error
          ? caughtError.message
          : "Could not generate your trip. Make sure the backend is running.",
      );
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <main className="shell">
      <section className="planner">
        <div className="intro">
          <p className="eyebrow">Trip Buddy</p>
          <h1>Plan a simple trip in seconds.</h1>
          <p>
            Enter where you are going, when you are going, and how many people
            are coming. Trip Buddy will draft a clean day-by-day itinerary.
          </p>
        </div>

        <form className="trip-form" onSubmit={handleSubmit}>
          <div className="destination-field">
            <label>
              Destination
              <input
                autoComplete="off"
                value={destination}
                onChange={(event) => {
                  setSelectedDestination("");
                  setDestination(event.target.value);
                }}
                placeholder="Paris, Tokyo, New York City"
                type="text"
              />
            </label>

            {destinationSuggestions.length > 0 ? (
              <div className="suggestions" role="listbox">
                {destinationSuggestions.map((suggestion) => (
                  <button
                    className="suggestion"
                    key={suggestion.placeId}
                    onClick={() => {
                      setDestination(suggestion.label);
                      setSelectedDestination(suggestion.label);
                      setDestinationSuggestions([]);
                    }}
                    type="button"
                  >
                    {suggestion.label}
                  </button>
                ))}
                <span className="google-attribution">Powered by Google</span>
              </div>
            ) : null}

            {isSearchingDestinations ? (
              <span className="destination-status">Searching...</span>
            ) : null}
          </div>

          <div className="form-grid">
            <label>
              Start date
              <input
                value={startDate}
                min={today}
                onChange={(event) => {
                  const nextStartDate = event.target.value;
                  setStartDate(nextStartDate);
                  if (endDate && endDate <= nextStartDate) {
                    setEndDate("");
                  }
                }}
                type="date"
              />
            </label>

            <label>
              End date
              <input
                value={endDate}
                min={endDateMin}
                onChange={(event) => setEndDate(event.target.value)}
                type="date"
              />
            </label>
          </div>

          <label>
            Travelers
            <input
              min={1}
              max={20}
              value={travelers}
              onChange={(event) => setTravelers(Number(event.target.value))}
              type="number"
            />
          </label>

          <button disabled={!canSubmit || isLoading} type="submit">
            {isLoading ? "Generating..." : "Generate Trip"}
          </button>

          {error ? <p className="error">{error}</p> : null}
        </form>
      </section>

      {trip ? (
        <section className="results" aria-live="polite">
          <div className="results-header">
            <div>
              <p className="eyebrow">Your itinerary</p>
              <h2>{trip.title}</h2>
            </div>
            <p className="trip-meta">
              {formatDate(trip.startDate)} to {formatDate(trip.endDate)} |{" "}
              {trip.travelers} {trip.travelers === 1 ? "traveler" : "travelers"}
            </p>
          </div>

          <div className="days">
            {trip.days.map((day) => (
              <article className="day-card" key={day.dayNumber}>
                <div className="day-heading">
                  <span>Day {day.dayNumber}</span>
                  <time>{formatDate(day.date)}</time>
                </div>
                <h3>{day.summary}</h3>
                <div className="activity-list">
                  <Activity label="Morning" value={day.morning} />
                  <Activity label="Afternoon" value={day.afternoon} />
                  <Activity label="Evening" value={day.evening} />
                  <Activity label="Notes" value={day.notes} />
                </div>
              </article>
            ))}
          </div>
        </section>
      ) : null}
    </main>
  );
}

function Activity({ label, value }: { label: string; value: string }) {
  return (
    <div className="activity">
      <strong>{label}</strong>
      <p>{value}</p>
    </div>
  );
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat("en", {
    month: "short",
    day: "numeric",
    year: "numeric",
  }).format(new Date(`${value}T00:00:00`));
}

async function readApiError(response: Response) {
  try {
    const data = (await response.json()) as ApiErrorResponse;
    return (
      data.message ??
      data.detail ??
      data.errors?.[0] ??
      "Could not generate your trip. Check your trip details."
    );
  } catch {
    return "Could not generate your trip. Make sure the backend is running.";
  }
}

function addDays(value: string, days: number) {
  const date = new Date(`${value}T00:00:00`);
  date.setDate(date.getDate() + days);
  return toDateInputValue(date);
}

function toDateInputValue(date: Date) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}
