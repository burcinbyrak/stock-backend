from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
import os
from datetime import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SAMPLE_DATA = {
    "AAPL": [
        {"date": "2024-06-01", "price": 190.12},
        {"date": "2024-06-02", "price": 191.45},
        {"date": "2024-06-03", "price": 192.10},
        {"date": "2024-06-04", "price": 193.44},
        {"date": "2024-06-05", "price": 194.82},
        {"date": "2024-06-06", "price": 195.07},
        {"date": "2024-06-07", "price": 196.11},
    ],
    "MSFT": [
        {"date": "2024-06-01", "price": 420.10},
        {"date": "2024-06-02", "price": 421.15},
        {"date": "2024-06-03", "price": 423.05},
        {"date": "2024-06-04", "price": 425.34},
        {"date": "2024-06-05", "price": 426.90},
        {"date": "2024-06-06", "price": 427.80},
        {"date": "2024-06-07", "price": 429.25},
    ],
    "GOOGL": [
        {"date": "2024-06-01", "price": 172.40},
        {"date": "2024-06-02", "price": 173.10},
        {"date": "2024-06-03", "price": 174.25},
        {"date": "2024-06-04", "price": 175.05},
        {"date": "2024-06-05", "price": 176.30},
        {"date": "2024-06-06", "price": 177.10},
        {"date": "2024-06-07", "price": 178.45},
    ],
    "AMZN": [
        {"date": "2024-06-01", "price": 185.10},
        {"date": "2024-06-02", "price": 186.40},
        {"date": "2024-06-03", "price": 187.25},
        {"date": "2024-06-04", "price": 188.75},
        {"date": "2024-06-05", "price": 189.95},
        {"date": "2024-06-06", "price": 191.20},
        {"date": "2024-06-07", "price": 192.55},
    ],
    "NVDA": [
        {"date": "2024-06-01", "price": 118.40},
        {"date": "2024-06-02", "price": 119.80},
        {"date": "2024-06-03", "price": 120.90},
        {"date": "2024-06-04", "price": 122.15},
        {"date": "2024-06-05", "price": 123.70},
        {"date": "2024-06-06", "price": 124.95},
        {"date": "2024-06-07", "price": 126.30},
    ],
    "META": [
        {"date": "2024-06-01", "price": 500.80},
        {"date": "2024-06-02", "price": 502.30},
        {"date": "2024-06-03", "price": 505.20},
        {"date": "2024-06-04", "price": 507.60},
        {"date": "2024-06-05", "price": 509.50},
        {"date": "2024-06-06", "price": 511.10},
        {"date": "2024-06-07", "price": 513.45},
    ],
    "TSLA": [
        {"date": "2024-06-01", "price": 244.80},
        {"date": "2024-06-02", "price": 246.20},
        {"date": "2024-06-03", "price": 247.90},
        {"date": "2024-06-04", "price": 249.40},
        {"date": "2024-06-05", "price": 250.90},
        {"date": "2024-06-06", "price": 252.35},
        {"date": "2024-06-07", "price": 255.10},
    ],
}


@app.get("/")
def root():
    return {"status": "ok"}


@app.get("/api/stocks")
def get_stock_data(ticker: str):
    ticker_key = ticker.upper()
    fallback_data = SAMPLE_DATA.get(ticker_key)
    if fallback_data:
        return fallback_data

    try:
        api_key = os.getenv("ALPHA_VANTAGE_API_KEY", "demo")
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "TIME_SERIES_DAILY_ADJUSTED",
            "symbol": ticker_key,
            "apikey": api_key,
            "outputsize": "compact",
        }
        response = requests.get(url, params=params, timeout=20)
        response.raise_for_status()
        data = response.json()

        if "Time Series (Daily)" not in data:
            if "Information" in data:
                raise HTTPException(status_code=429, detail=data["Information"])
            raise HTTPException(status_code=500, detail=data)

        series = data["Time Series (Daily)"]
        result = []
        for day, values in list(series.items())[:30]:
            close_price = values.get("4. close")
            if close_price is None:
                continue
            try:
                dt = datetime.strptime(day, "%Y-%m-%d")
            except ValueError:
                dt = datetime.fromisoformat(day)
            result.append({
                "date": dt.strftime("%Y-%m-%d"),
                "price": round(float(close_price), 2),
            })

        result.reverse()
        return result
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
