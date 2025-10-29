import yfinance as yf
from fred import Fred
import ssl
from datetime import datetime, timedelta
from typing import List, Dict, Any
from app.models.schemas import SimulationRequest
import xmltodict
import json
import os

ssl._create_default_https_context = ssl._create_unverified_context

class MarketDataService:
    stock_cache: Dict[str, Dict[str, Any]] = {}
    yield_cache: Dict[str, float] = {}

    def get_stock_data(self, symbol: str, horizon_days: str, interval: str = "1d") -> list:
        cache_key = f"{symbol.upper()}_{horizon_days}"
        cached = self.stock_cache.get(cache_key)
        if cached and (datetime.utcnow() - cached["timestamp"]).seconds < 3600:
            return cached["data"]
        
        stock = yf.Ticker(symbol)
        period_map = {
            "1M": "2y",
            "3M": "3y",
            "6M": "4y",
            "1Y": "5y",
            "2Y": "7y",
            "5Y": "10y",
            "10Y": "15y"
        }

        horizon = horizon_days.upper().strip()
        if horizon not in period_map:
            raise ValueError("Invalid length of time")
        period = period_map[horizon]

        hist = stock.history(period=period, interval=interval)

        data = []
        
        for date, row in hist.iterrows():
            data.append({
                "Date": str(date.date()),
                "Open": float(row["Open"]),
                "High": float(row["High"]),
                "Low": float(row["Low"]),
                "Close": float(row["Close"])
                })
        
        self.stock_cache[cache_key] = {
            "data": data,
            "timestamp": datetime.utcnow()
        }
        return data
        

    def get_yield_data(self, horizon_days: str) -> float:
        cache_key = horizon_days.upper()
        if cache_key in self.yield_cache:
            return self.yield_cache[cache_key]

        series_map = {
            "1M": "DGS1MO",
            "3M": "DGS3MO",
            "6M": "DGS6MO",
            "1Y": "DGS1",
            "2Y": "DGS2",
            "5Y": "DGS5",
            "10Y": "DGS10"
        }

        key = horizon_days.upper().strip()
        if key not in series_map:
            raise ValueError("Invalid length of time")
        
        series_id = series_map[key]
        fr = Fred(api_key=os.getenv("FRED_API_KEY"))

        raw = fr.series.observations(series_id, limit=10, sort_order='desc')
        data_dict = xmltodict.parse(raw)
        json_data = json.dumps(data_dict)
        res = json.loads(json_data)

        observations = res.get("observations", []).get("observation", [])
        if isinstance(observations, dict):
            observations = [observations]
        for i in observations:
            v = i.get("@value")
            if v and v != ".":
                val = float(v)/100.0
                self.yield_cache[cache_key] = val
                return val
        return 0.03

    
