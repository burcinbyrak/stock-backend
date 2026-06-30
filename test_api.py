import requests
r = requests.get('http://127.0.0.1:8000/api/stocks?ticker=AAPL', timeout=30)
print('status', r.status_code)
print(r.text[:500])
