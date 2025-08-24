import os
from typing import List, Dict, Any, Optional

import requests
from flask import current_app


FSQ_BASE_URL = 'https://api.foursquare.com/v3/places/search'


CATEGORY_QUERY = {
    'restaurant': 'restaurant',
    'park': 'park',
    'attraction': 'tourist attraction',
}


def search_places(lat: float, lon: float, place_type: str = 'restaurant', limit: int = 20, radius: int = 4000) -> List[Dict[str, Any]]:
    api_key = current_app.config.get('FSQ_API_KEY')
    if not api_key:
        return []
    headers = {
        'Authorization': api_key,
        'Accept': 'application/json',
    }
    query = CATEGORY_QUERY.get(place_type, 'restaurant')

    params = {
        'll': f"{lat:.6f},{lon:.6f}",
        'radius': radius,
        'limit': max(1, min(limit, 50)),
        'query': query,
        'sort': 'DISTANCE',
    }

    try:
        resp = requests.get(FSQ_BASE_URL, headers=headers, params=params, timeout=20)
        if resp.status_code != 200:
            return []
        payload = resp.json()
    except requests.RequestException:
        return []

    results = payload.get('results', [])
    out: List[Dict[str, Any]] = []
    for r in results:
        geocodes = r.get('geocodes', {})
        main = geocodes.get('main') or {}
        location = r.get('location') or {}
        out.append({
            'fsq_id': r.get('fsq_id'),
            'name': r.get('name'),
            'address': ", ".join([p for p in [location.get('address'), location.get('locality'), location.get('region')] if p]),
            'latitude': main.get('latitude'),
            'longitude': main.get('longitude'),
            'categories': [c.get('name') for c in (r.get('categories') or [])],
            'distance': r.get('distance'),
        })
    return out