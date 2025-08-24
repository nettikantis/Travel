import os
from typing import Optional, Dict, Any

import requests


USER_AGENT = os.getenv('GEOCODING_USER_AGENT', 'SmartTravelDashboard/1.0 (https://example.com)')
CONTACT_EMAIL = os.getenv('GEOCODING_CONTACT_EMAIL', '')


def geocode_city(city: str) -> Optional[Dict[str, Any]]:
    if not city:
        return None

    params = {
        'q': city,
        'format': 'jsonv2',
        'limit': 1,
    }
    if CONTACT_EMAIL:
        params['email'] = CONTACT_EMAIL

    headers = {
        'User-Agent': USER_AGENT,
    }

    try:
        resp = requests.get('https://nominatim.openstreetmap.org/search', params=params, headers=headers, timeout=15)
        if resp.status_code != 200:
            return None
        data = resp.json()
        if not data:
            return None
    except requests.RequestException:
        return None

    item = data[0]
    try:
        lat = float(item.get('lat'))
        lon = float(item.get('lon'))
    except (TypeError, ValueError):
        return None

    return {
        'lat': lat,
        'lon': lon,
        'display_name': item.get('display_name'),
        'class': item.get('class'),
        'type': item.get('type'),
    }