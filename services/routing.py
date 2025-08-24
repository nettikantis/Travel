from typing import Dict, Any, Optional

import requests
from flask import current_app


PROFILE_MAP = {
    'driving': 'driving-car',
    'cycling': 'cycling-regular',
    'walking': 'foot-walking',
}


def get_route(start_lat: float, start_lon: float, end_lat: float, end_lon: float, mode: str = 'driving') -> Dict[str, Any]:
    profile = PROFILE_MAP.get(mode, 'driving-car')
    url = f'https://api.openrouteservice.org/v2/directions/{profile}'
    key = current_app.config.get('ORS_API_KEY')
    if not key:
        return {}
    headers = {'Authorization': key, 'Content-Type': 'application/json'}
    body = {
        'coordinates': [[start_lon, start_lat], [end_lon, end_lat]],
    }
    try:
        r = requests.post(url, headers=headers, json=body, timeout=25)
        return r.json() if r.ok else {}
    except requests.RequestException:
        return {}


def estimate_cost(distance_km: float, mode: str = 'driving', cost_per_km: Optional[float] = None) -> Dict[str, Any]:
    # Default assumptions for cost per km (can be overridden by request)
    # Driving estimate includes fuel + maintenance approximations
    defaults = {
        'driving': 0.25,   # $/km
        'cycling': 0.02,   # maintenance/wear
        'walking': 0.00,   # free
    }
    cpk = cost_per_km if cost_per_km is not None else defaults.get(mode, 0.25)
    total = round(distance_km * cpk, 2)
    return {
        'mode': mode,
        'distance_km': round(distance_km, 2),
        'cost_per_km': cpk,
        'estimated_cost': total,
    }