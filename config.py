import os


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev_secret_key')

    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///smart_travel.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Third-party API keys (all free tiers)
    FSQ_API_KEY = os.getenv('FSQ_API_KEY', '')  # Foursquare Places API (free tier)
    OWM_API_KEY = os.getenv('OWM_API_KEY', '')  # OpenWeatherMap API key
    ORS_API_KEY = os.getenv('ORS_API_KEY', '')  # OpenRouteService API key

    # Currency conversion (exchangerate.host is free and requires no key by default)
    EXCHANGE_API_BASE = os.getenv('EXCHANGE_API_BASE', 'https://api.exchangerate.host')

    # App specifics
    DEFAULT_SEARCH_CITY = os.getenv('DEFAULT_SEARCH_CITY', 'Paris')