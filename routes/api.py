from flask import Blueprint, request, jsonify

from models import Bookmark
from extensions import db
from services.places import search_places
from services.weather import get_current_weather, get_forecast, summarize_daily_forecast
from services.routing import get_route, estimate_cost
from services.currency import convert

api_bp = Blueprint('api', __name__)


@api_bp.get('/places')
def api_places():
    lat = float(request.args.get('lat'))
    lon = float(request.args.get('lon'))
    place_type = request.args.get('type', 'restaurant')
    return jsonify(search_places(lat, lon, place_type=place_type, limit=20))


@api_bp.get('/weather')
def api_weather():
    lat = float(request.args.get('lat'))
    lon = float(request.args.get('lon'))
    current = get_current_weather(lat, lon)
    forecast = get_forecast(lat, lon)
    summary = summarize_daily_forecast(forecast)
    return jsonify({'current': current, 'forecast': summary})


@api_bp.get('/route')
def api_route():
    start_lat = float(request.args.get('start_lat'))
    start_lon = float(request.args.get('start_lon'))
    end_lat = float(request.args.get('end_lat'))
    end_lon = float(request.args.get('end_lon'))
    mode = request.args.get('mode', 'driving')
    route = get_route(start_lat, start_lon, end_lat, end_lon, mode=mode)
    # Extract distance in km from route
    distance_km = 0.0
    try:
        summary = route['features'][0]['properties']['summary']
        distance_km = summary['distance'] / 1000.0
    except Exception:
        pass
    cost = estimate_cost(distance_km, mode=mode)
    return jsonify({'route': route, 'distance_km': distance_km, 'cost': cost})


@api_bp.get('/currency')
def api_currency():
    amount = float(request.args.get('amount', '1'))
    from_cur = request.args.get('from', 'USD')
    to_cur = request.args.get('to', 'EUR')
    return jsonify(convert(amount, from_cur, to_cur))


# Bookmarks CRUD
@api_bp.get('/bookmarks')
def list_bookmarks():
    rows = Bookmark.query.order_by(Bookmark.created_at.desc()).all()
    return jsonify([b.to_dict() for b in rows])


@api_bp.post('/bookmarks')
def create_bookmark():
    data = request.get_json() or {}
    b = Bookmark(
        name=data.get('name'),
        city=data.get('city'),
        category=data.get('category'),
        address=data.get('address'),
        latitude=float(data.get('latitude')),
        longitude=float(data.get('longitude')),
        note=data.get('note'),
    )
    db.session.add(b)
    db.session.commit()
    return jsonify(b.to_dict()), 201


@api_bp.delete('/bookmarks/<int:bookmark_id>')
def delete_bookmark(bookmark_id: int):
    b = Bookmark.query.get_or_404(bookmark_id)
    db.session.delete(b)
    db.session.commit()
    return jsonify({'success': True})