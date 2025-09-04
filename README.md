# FastAPI URL Shortener Microservice

A production-style microservice that shortens URLs, redirects, and tracks basic analytics.

## Features
- Create short URLs with optional custom code
- Default validity 30 minutes if not provided
- Unique shortcode generation
- Redirect with expiry checks
- Stats: total clicks, creation & expiry, per-click timestamp, referrer, and coarse geo (from headers)
- Custom logging middleware writing structured logs to a file (no console prints)
- Simple API-key auth for management endpoints (not required for redirect)

## Endpoints
- `POST /shorturls` (auth required): Create a short URL
- `GET /{shortcode}`: Redirect to the original URL
- `GET /shorturls/{shortcode}/stats` (auth required): Retrieve usage stats

### Request/Response (Create)
**Request**
```json
{
  "url": "https://example.com/very/long/path",
  "validity": 30,
  "shortcode": "abcd1"
}
```
**Response 201**
```json
{
  "shortLink": "http://localhost:8000/abcd1",
  "expiry": "2025-01-01T10:30:00Z"
}
```

### Stats Response
```json
{
  "totalClicks": 12,
  "originalUrl": "https://example.com/very/long/path",
  "createdAt": "2025-09-04T13:50:00Z",
  "expiry": "2025-09-04T15:00:00Z",
  "clickDetails": [
    {"timestamp": "2025-09-04T14:10:00Z", "referrer": "https://google.com", "geo": "IN"}
  ]
}
```

## Headers for Analytics
- `Referer`: captured automatically if present
- `X-Geo-Country`: optional, pass a coarse country code (e.g., `IN`, `US`)

## Run Locally
```bash
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

## Auth
For management endpoints, include:
```
x-api-key: supersecretkey123
```

> **Note:** This service uses SQLite with SQLAlchemy. Tables auto-create on startup.
