## Smart Travel Companion Dashboard

A Python/Flask web app that helps travelers explore destinations with places, weather, routing cost estimates, currency rates, bookmarks, and an interactive map.

### Features
- Place recommendations via Foursquare Places (free tier)
- Geocoding via OpenStreetMap Nominatim (free)
- Weather: OpenWeatherMap current + 5-day forecast (free tier)
- Travel cost estimator using OpenRouteService directions (free tier)
- Currency conversion via ExchangeRate-API (free plan)
- Interactive map with Leaflet and OpenStreetMap tiles
- Charts with Chart.js for weather and costs
- Bookmarks stored in SQLite

### Project Structure
```
app/
  __init__.py
  models.py
  routes/
    api.py
    main.py
  templates/
    index.html
  static/
    css/styles.css
    js/app.js
app.py
requirements.txt
.env.example
```

### Prerequisites
- Python 3.10+
- API keys:
  - Foursquare Places API (for places)
  - OpenWeatherMap API key
  - OpenRouteService API key
  - ExchangeRate-API key (optional but recommended)

### Setup
1. Create and activate a virtual environment.
```bash
python3 -m venv .venv
source .venv/bin/activate
```
2. Install dependencies.
```bash
pip install -r requirements.txt
```
3. Create a `.env` file from the example and fill in your keys.
```bash
cp .env.example .env
# edit .env in your editor
```
4. Initialize the SQLite database (auto-creates `instance/app.db`).
```bash
python -c "from app import create_app; from app import db; app=create_app();\nctx=app.app_context(); ctx.push(); db.create_all(); print('DB initialized');"
```

### Run
```bash
FLASK_APP=app.py flask run --host=0.0.0.0 --port=5000
# or
python app.py
```
Visit http://localhost:5000 in your browser.

### Notes on Free APIs
- Foursquare free tier requires an API key; rate limits apply.
- OpenWeatherMap free tier allows current and 5-day forecast; `units=metric` used.
- OpenRouteService offers free directions for multiple modes with daily quota.
- ExchangeRate-API free plan returns rates for a base currency.

### Environment Variables
- `SECRET_KEY` (required)
- `DATABASE_URL` (optional, defaults to SQLite under `instance/`)
- `FOURSQUARE_API_KEY`
- `OPENWEATHER_API_KEY`
- `ORS_API_KEY`
- `EXCHANGERATE_API_KEY` (optional)

### Security
- Do not commit your `.env` file.
- API calls are proxied via the Flask backend; keys are not exposed to the browser.

### Quick tips
- If places/weather/currency are empty, ensure keys are set in `.env` and the free tier quotas are not exceeded.
- To reset the route selection, click the map a third time or press "Clear".

### License
MIT
