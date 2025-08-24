from flask import Blueprint, render_template, request, current_app

from services.geocoding import geocode_city
from services.places import search_places
from services.weather import get_current_weather, get_forecast, summarize_daily_forecast

pages_bp = Blueprint('pages', __name__)


@pages_bp.route('/')
def home():
    city = request.args.get('city') or current_app.config.get('DEFAULT_SEARCH_CITY', 'Paris')
    geocoded = geocode_city(city)
    lat = geocoded['lat'] if geocoded else 48.8566
    lon = geocoded['lon'] if geocoded else 2.3522

    places = search_places(lat, lon, place_type='attraction', limit=8)
    current = get_current_weather(lat, lon)
    forecast_raw = get_forecast(lat, lon)
    forecast_summary = summarize_daily_forecast(forecast_raw)

    return render_template('index.html',
                           city=city,
                           lat=lat,
                           lon=lon,
                           places=places,
                           weather=current,
                           forecast=forecast_summary)