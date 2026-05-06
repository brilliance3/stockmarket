from __future__ import annotations

import pandas as pd

from app.services.alpha_vantage_service import AlphaVantageService


def _normalize_daily_time_series(payload: dict) -> pd.DataFrame:
    ts = payload.get("Time Series (Daily)", {})
    rows = []
    for d, values in ts.items():
        rows.append(
            {
                "date": pd.to_datetime(d),
                "open": float(values.get("1. open", 0.0)),
                "high": float(values.get("2. high", 0.0)),
                "low": float(values.get("3. low", 0.0)),
                "close": float(values.get("4. close", 0.0)),
                "volume": float(values.get("5. volume", 0.0)),
            }
        )
    if not rows:
        return pd.DataFrame(columns=["date", "open", "high", "low", "close", "volume"])
    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    return df


async def get_market_data(symbol: str, outputsize: str = "compact") -> pd.DataFrame:
    service = AlphaVantageService()
    if not service.enabled:
        return pd.DataFrame(columns=["date", "open", "high", "low", "close", "volume"])
    payload = await service.get_daily(symbol=symbol, outputsize=outputsize)
    return _normalize_daily_time_series(payload)
