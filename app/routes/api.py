from flask import Blueprint, request, jsonify, current_app
import os
import requests
from ..models import Bookmark
from .. import db

bp = Blueprint("api", __name__)


def get_env(key, default=""):
    value = os.environ.get(key)
    return value if value is not None else default


# ---------- Geocoding (Nominatim - free) ----------

def geocode_city(query):
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": query, "format": "json", "limit": 1}
    headers = {"User-Agent": "SmartTravelCompanion/1.0"}
    r = requests.get(url, params=params, headers=headers, timeout=15)
    r.raise_for_status()
    data = r.json()
    if not data:
        return None
    item = data[0]
    return {"lat": float(item["lat"]), "lon": float(item["lon"]), "display_name": item.get("display_name", query)}


# ---------- Places (Foursquare free tier) ----------

def fetch_places(lat, lon, category="13065", limit=12):
    # Default category: parks. Other examples: restaurants 13065? (Foursquare mapping uses many IDs)
    api_key = get_env("FOURSQUARE_API_KEY")
    if not api_key:
        return []
    url = "https://api.foursquare.com/v3/places/search"
    headers = {"Authorization": api_key, "Accept": "application/json"}
    params = {
        "ll": f"{lat},{lon}",
        "radius": 8000,
        "limit": limit,
        "sort": "DISTANCE",
        "categories": category,
    }
    r = requests.get(url, headers=headers, params=params, timeout=15)
    if r.status_code != 200:
        return []
    results = []
    for p in r.json().get("results", []):
        geocodes = p.get("geocodes", {})
        main_geo = geocodes.get("main") or {}
        location = p.get("location", {})
        results.append({
            "id": p.get("fsq_id"),
            "name": p.get("name"),
            "lat": main_geo.get("latitude"),
            "lon": main_geo.get("longitude"),
            "address": ", ".join(filter(None, [location.get("address"), location.get("locality"), location.get("country")])),
            "categories": [c.get("name") for c in p.get("categories", [])],
            "distance": p.get("distance"),
        })
    return results


# ---------- Weather (OpenWeatherMap free) ----------

def fetch_weather(lat, lon):
    api_key = get_env("OPENWEATHER_API_KEY")
    if not api_key:
        return None
    base = "https://api.openweathermap.org/data/2.5"
    # Current
    current = requests.get(f"{base}/weather", params={"lat": lat, "lon": lon, "appid": api_key, "units": "metric"}, timeout=15)
    # Forecast
    forecast = requests.get(f"{base}/forecast", params={"lat": lat, "lon": lon, "appid": api_key, "units": "metric"}, timeout=15)
    if current.status_code != 200 or forecast.status_code != 200:
        return None
    return {"current": current.json(), "forecast": forecast.json()}


# ---------- Routing and cost (OpenRouteService free) ----------

def fetch_route_and_cost(start_lat, start_lon, end_lat, end_lon, mode="driving-car", fuel_price_per_liter=1.8, fuel_efficiency_l_per_100km=7.5, transit_cost_per_km=0.1):
    api_key = get_env("ORS_API_KEY")
    if not api_key:
        return None
    url = f"https://api.openrouteservice.org/v2/directions/{mode}"
    headers = {"Authorization": api_key, "Content-Type": "application/json"}
    body = {
        "coordinates": [
            [start_lon, start_lat],
            [end_lon, end_lat]
        ]
    }
    r = requests.post(url, headers=headers, json=body, timeout=20)
    if r.status_code != 200:
        return None
    data = r.json()
    summary = data["features"][0]["properties"]["summary"]
    distance_km = summary["distance"] / 1000.0
    duration_min = summary["duration"] / 60.0

    cost_breakdown = {}
    if mode.startswith("driving"):
        liters_used = distance_km * (fuel_efficiency_l_per_100km / 100.0)
        fuel_cost = liters_used * fuel_price_per_liter
        cost_breakdown = {"fuel_cost": round(fuel_cost, 2)}
    elif mode.startswith("cycling"):
        cost_breakdown = {"bike_cost": 0.0}
    elif mode.startswith("foot"):
        cost_breakdown = {"walking_cost": 0.0}
    else:
        # Generic per-km cost for public transit (placeholder)
        cost_breakdown = {"transit_cost": round(distance_km * transit_cost_per_km, 2)}

    return {
        "distance_km": round(distance_km, 2),
        "duration_min": round(duration_min, 1),
        "cost_breakdown": cost_breakdown,
        "geometry": data["features"][0]["geometry"],
    }


# ---------- Currency (ExchangeRate-API free) ----------

def fetch_currency(base="USD"):
    api_key = get_env("EXCHANGERATE_API_KEY")
    if not api_key:
        return None
    url = f"https://v6.exchangerate-api.com/v6/{api_key}/latest/{base}"
    r = requests.get(url, timeout=15)
    if r.status_code != 200:
        return None
    return r.json()


@bp.route("/search")
def search():
    city = request.args.get("q", "")
    category = request.args.get("category", "13065")
    if not city:
        return jsonify({"error": "Missing q"}), 400
    geo = geocode_city(city)
    if not geo:
        return jsonify({"error": "Location not found"}), 404
    lat, lon = geo["lat"], geo["lon"]
    places = fetch_places(lat, lon, category)
    weather = fetch_weather(lat, lon)
    return jsonify({"geo": geo, "places": places, "weather": weather})


@bp.route("/route", methods=["POST"])
def route():
    data = request.get_json(force=True)
    start = data.get("start")
    end = data.get("end")
    mode = data.get("mode", "driving-car")
    if not start or not end:
        return jsonify({"error": "Missing start or end"}), 400
    result = fetch_route_and_cost(start["lat"], start["lon"], end["lat"], end["lon"], mode)
    if not result:
        return jsonify({"error": "Routing failed"}), 400
    return jsonify(result)


@bp.route("/currency")
def currency():
    base = request.args.get("base", "USD")
    data = fetch_currency(base)
    if not data:
        return jsonify({"error": "Currency unavailable"}), 400
    return jsonify(data)


# ---- Bookmarks CRUD ----
@bp.route("/bookmarks", methods=["GET"])
def list_bookmarks():
    items = Bookmark.query.order_by(Bookmark.created_at.desc()).all()
    return jsonify([i.to_dict() for i in items])


@bp.route("/bookmarks", methods=["POST"])
def create_bookmark():
    data = request.get_json(force=True)
    required = ["name", "lat", "lon"]
    if any(k not in data for k in required):
        return jsonify({"error": "Missing fields"}), 400
    bookmark = Bookmark(
        name=data.get("name"),
        city=data.get("city"),
        country=data.get("country"),
        lat=float(data.get("lat")),
        lon=float(data.get("lon")),
    )
    db.session.add(bookmark)
    db.session.commit()
    return jsonify(bookmark.to_dict()), 201


@bp.route("/bookmarks/<int:item_id>", methods=["DELETE"])
def delete_bookmark(item_id):
    item = Bookmark.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({"status": "deleted"})