# Architecture

## Overview

Trip Buddy is a web app that generates a day-by-day travel itinerary from a destination, date range, and number of travelers.

The MVP should stay simple: the user submits trip details, the backend calls an AI provider, and the frontend displays the generated itinerary.

## MVP Stack

- Frontend: Next.js
- Backend: FastAPI
- AI: External AI model API
- Database: Not required for MVP
- Hosting: Vercel for frontend, Google Cloud Run for backend

## Request Flow

1. User enters trip details in the Next.js app.
2. Frontend sends the request to the FastAPI backend.
3. Backend validates the input.
4. Backend calls the AI provider.
5. Backend validates the AI response.
6. Frontend displays the itinerary.

## Backend

FastAPI will expose an API endpoint for trip generation.

The backend is responsible for:

- Validating destination, dates, and traveler count
- Calling the AI provider
- Returning structured itinerary JSON
- Handling API and validation errors
- Keeping API keys and secrets out of the frontend

## Frontend

Next.js will provide the user interface.

The frontend is responsible for:

- Rendering the trip generation form
- Handling client-side validation
- Calling the backend API
- Showing loading and error states
- Displaying the itinerary in a clean day-by-day layout

## Database

Supabase is planned for future versions, but the MVP does not require a database.

Supabase can be added later for:

- User accounts
- Saved trips
- Shareable itineraries
- User preferences
- Trip history

## Google Cloud

Google Cloud may be used for backend hosting and future travel-related APIs.

Possible uses:

- Cloud Run for hosting the FastAPI backend
- Secret Manager for API keys
- Cloud Logging for backend logs
- Places API for real location data
- Maps API for routes and map views

## Future Additions

- Supabase auth
- Saved trips
- Shareable itineraries
- Google Places API
- Google Maps API
- Trip editing
- User preferences
- Regenerate a day or activity
