import numpy as np
from symtable import Symbol
import pandas as pd
from app.services.market_data import MarketDataService
from app.models.schemas import SimulationRequest
from typing import Literal
import math
import matplotlib 
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64

def get_closing_data(symbol: str, horizon_days: str) -> pd.Series:
    sr = MarketDataService()
    stock_data = sr.get_stock_data(symbol, horizon_days)
    closing = pd.Series([item["Close"] for item in stock_data], dtype='float64')
    if closing.size < 2:
        raise RuntimeError("Not enough price data")
    return closing


def drift_rate(horizon_days: str, symbol: str, mode: Literal['historical', 'risk_neutral'] = 'historical'):
    sr = MarketDataService()
    if mode == 'risk_neutral':
        risk_free = sr.get_yield_data(horizon_days)
        return float(risk_free)
    else:
        closing = get_closing_data(symbol, horizon_days)
        log_daily = np.log(closing).diff().dropna()
        if len(log_daily) < 30:
            raise RuntimeError("Not enough data to estimate returns/volatility.")

        drift = float(log_daily.mean()) * 252
        return drift

def vol_drift(horizon_days: str, symbol: str, mode: Literal['historical', 'risk_neutral'] = 'historical'):
    closing = get_closing_data(symbol, horizon_days)
            
    log_daily = np.log(closing).diff().dropna()
    if len(log_daily) < 30:
        raise RuntimeError("Not enough data to estimate returns/volatility.")
    drift = float(log_daily.mean()) * 252
    sr = MarketDataService()

    sigma = float(log_daily.std(ddof=1) * math.sqrt(252.0))
    if mode == 'risk_neutral':
        r = sr.get_yield_data(horizon_days)
        return {
            "drift": r,
            "vol": sigma
            }
    else:
        return {
            "drift": drift,
            "vol": sigma
        }

def generate_chart(paths, S0, symbol, horizon_days, simulations):
    plt.figure(figsize=(12, 7))
    paths_to_plot = min(100, paths.shape[1])

    for i in range(paths_to_plot):
        plt.plot(paths[:, i], alpha=0.4, linewidth=0.6, color='#596578', zorder=1)
    
    terminal_prices = paths[-1, :]
    sorted_indices = np.argsort(terminal_prices)

    worst_id = sorted_indices[int(0.05 * len(sorted_indices))]
    worst_price = paths[-1, worst_id]
    plt.plot(paths[:, worst_id], color='#fa2323', linewidth=2.0, label=f'Worst case: ${worst_price:.2f}', zorder=5)

    median_id = sorted_indices[int(0.5 * len(sorted_indices))]
    median_price = paths[-1, median_id]
    plt.plot(paths[:, median_id], color='#2375fa', linewidth=2.0, label=f'Median: ${median_price:.2f}', zorder=5)

    best_id = sorted_indices[int(0.95 * len(sorted_indices))]
    best_price = paths[-1, best_id]
    plt.plot(paths[:, best_id], color='#33f030', linewidth=2.0, label=f'Best case: ${best_price:.2f}', zorder=5)
    
    print(f"Worst case (5th percentile) final price: ${paths[-1, worst_id]:.2f}")
    print(f"Median (50th percentile) final price: ${paths[-1, median_id]:.2f}")
    print(f"Best case (95th percentile) final price: ${paths[-1, best_id]:.2f}")
    print(f"Initial price: ${S0:.2f}")

    plt.title(f'Monte Carlo Simulation - {symbol} ({horizon_days}) - {simulations} paths')
    plt.ylabel('Stock Price')
    plt.xlabel('horizon')
    plt.grid('true', alpha=0.3)
    plt.axhline(y=S0, color='gray', linestyle='--', linewidth=1, alpha=0.5, label=f'Initial: ${S0:.2f}')
    plt.legend(loc='best', framealpha=0.9)

    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=200, bbox_inches='tight')
    buffer.seek(0)

    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()

    return f"data:image/png;base64,{image_base64}"


def run_simulation(symbol: str, simulations: int, horizon_days: str, mode: Literal['historical', 'risk_neutral'] = 'historical'):
    days_map = {
        "1M": 21,
        "3M": 63,
        "6M": 126,
        "1Y": 252,
        "2Y": 504,
        "5Y": 1260,
        "10Y": 2520,
        }
    days = horizon_days.upper().strip()
    if days not in days_map:
        raise ValueError("Invalid length of time") 

    steps = days_map[days]
    dt = 1/252

    closing = get_closing_data(symbol, horizon_days)
    
    drift = drift_rate(horizon_days=days, symbol=symbol, mode=mode)
    vol = vol_drift(horizon_days=days, symbol=symbol, mode=mode)["vol"]

    drift_dt = (drift - 0.5 * (vol**2)) * dt
    vol_sqrt_dt = vol * np.sqrt(dt)

    S0 = float(closing.iloc[-1])
    Z = np.random.normal(size=(steps, simulations))
    log_increments = drift_dt + vol_sqrt_dt * Z
    paths = np.empty((steps + 1, simulations))
    paths[0, :] = S0
    paths[1:, :] = S0 * np.exp(np.cumsum(log_increments, axis=0))

    chart_image = generate_chart(paths, S0, symbol, horizon_days, simulations)

    return{
        "S0": float(S0),
        "horizon": horizon_days,
        "steps": steps,
        "mode": mode,
        "terminal": paths[-1, :].tolist(), 
        "chart_image": chart_image,
        "volatility": vol
    }