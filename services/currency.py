from typing import Dict, Any

import requests
from flask import current_app


def convert(amount: float, from_currency: str, to_currency: str) -> Dict[str, Any]:
    base = current_app.config.get('EXCHANGE_API_BASE', 'https://api.exchangerate.host')
    url = f'{base}/convert'
    params = {'from': from_currency.upper(), 'to': to_currency.upper(), 'amount': amount}
    try:
        r = requests.get(url, params=params, timeout=15)
        if not r.ok:
            return {'success': False}
        data = r.json()
    except requests.RequestException:
        return {'success': False}
    return {
        'success': True,
        'query': data.get('query'),
        'result': data.get('result'),
        'info': data.get('info'),
    }