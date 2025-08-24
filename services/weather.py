from typing import Dict, Any, List

import requests
from flask import current_app


def get_current_weather(lat: float, lon: float, units: str = 'metric') -> Dict[str, Any]:
    key = current_app.config.get('OWM_API_KEY')
    url = 'https://api.openweathermap.org/data/2.5/weather'
    params = {'lat': lat, 'lon': lon, 'appid': key, 'units': units}
    try:
        r = requests.get(url, params=params, timeout=15)
        return r.json() if r.ok else {}
    except requests.RequestException:
        return {}


def get_forecast(lat: float, lon: float, units: str = 'metric') -> Dict[str, Any]:
    key = current_app.config.get('OWM_API_KEY')
    url = 'https://api.openweathermap.org/data/2.5/forecast'
    params = {'lat': lat, 'lon': lon, 'appid': key, 'units': units}
    try:
        r = requests.get(url, params=params, timeout=20)
        return r.json() if r.ok else {}
    except requests.RequestException:
        return {}


def summarize_daily_forecast(forecast: Dict[str, Any]) -> List[Dict[str, Any]]:
    items = forecast.get('list', [])
    days: Dict[str, Dict[str, Any]] = {}
    for it in items:
        dt_txt = it.get('dt_txt')  # e.g., '2025-08-24 12:00:00'
        if not dt_txt:
            continue
        day = dt_txt.split(' ')[0]
        main = it.get('main', {})
        temp = main.get('temp')
        weather = (it.get('weather') or [{}])[0]
        if day not in days:
            days[day] = {
                'date': day,
                'temps': [],
                'icon': weather.get('icon'),
                'description': weather.get('description'),
            }
        days[day]['temps'].append(temp)
    out: List[Dict[str, Any]] = []
    for day, d in sorted(days.items()):
        temps = [t for t in d['temps'] if isinstance(t, (int, float))]
        avg = sum(temps) / len(temps) if temps else None
        out.append({'date': day, 'avg_temp': avg, 'icon': d['icon'], 'description': d['description']})
    return out