# Smart Travel Companion Dashboard

A beautiful, free-API powered travel dashboard built with Flask. It shows nearby places (Foursquare), current weather and 5‑day forecast (OpenWeatherMap), travel routes and cost estimates (OpenRouteService), optional currency conversion (exchangerate.host), a Leaflet map, and lets you bookmark favorite spots to SQLite.

## Features
- Nearby places: attractions, parks, restaurants (Foursquare Places API)
- Weather: current + 5‑day forecast with charts (OpenWeatherMap + Chart.js)
- Routes + cost: walking/cycling/driving with estimates (OpenRouteService)
- Currency conversion (optional, exchangerate.host — no API key required)
- Leaflet map visualization and Bootstrap UI
- SQLite bookmarks (save and remove)

## Screenshots
Add your screenshots here.

## Getting Started

### 1) Clone and enter the project
```bash
git clone <your-repo-url>
cd smart-travel-dashboard
```

### 2) Create and fill your .env
```bash
cp .env.example .env
```
Edit `.env` and set:
- `FSQ_API_KEY` from Foursquare Developer
- `OWM_API_KEY` from OpenWeatherMap
- `ORS_API_KEY` from OpenRouteService

Free alternatives used:
- Geocoding: OpenStreetMap Nominatim (keyless; set `GEOCODING_USER_AGENT` per etiquette)
- Currency: `exchangerate.host` (keyless)

### 3) Create a virtual environment and install deps
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4) Run the app
```bash
python app.py
```
Visit http://localhost:5000

## Project Structure
```
app.py
config.py
extensions.py
models.py
routes/
  api.py
  pages.py
services/
  geocoding.py
  places.py
  weather.py
  routing.py
  currency.py
templates/
  base.html
  index.html
static/
  css/styles.css
  js/main.js
```

## Notes
- Foursquare free tier has rate limits. Consider caching if needed.
- Nominatim requires a descriptive `User-Agent` and contact email per their [Usage Policy](https://operations.osmfoundation.org/policies/nominatim/).
- OpenWeatherMap and OpenRouteService require API keys. Free tiers are sufficient for testing.

## License
MIT
