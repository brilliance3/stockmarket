from __future__ import annotations

import numpy as np
import pandas as pd


def reconcile_image_and_market(image_df: pd.DataFrame, market_df: pd.DataFrame) -> dict:
    if image_df.empty or market_df.empty:
        return {
            "has_market_data": False,
            "match_score": 0.0,
            "current_price_error_pct": None,
            "trend_correlation": None,
        }

    img_prices = image_df["price"].astype(float).values
    mkt_prices = market_df["close"].astype(float).values

    n = min(len(img_prices), len(mkt_prices))
    img = img_prices[-n:]
    mkt = mkt_prices[-n:]

    def _norm(a: np.ndarray) -> np.ndarray:
        if np.max(a) == np.min(a):
            return np.zeros_like(a)
        return (a - np.min(a)) / (np.max(a) - np.min(a))

    img_n = _norm(img)
    mkt_n = _norm(mkt)
    corr = float(np.corrcoef(img_n, mkt_n)[0, 1]) if n > 2 else 0.0
    if np.isnan(corr):
        corr = 0.0

    img_current = float(img[-1])
    mkt_current = float(mkt[-1])
    err_pct = abs(img_current - mkt_current) / max(abs(mkt_current), 1e-6)
    match_score = max(0.0, min(1.0, (0.65 * ((corr + 1) / 2)) + (0.35 * (1 - min(err_pct, 1.0)))))

    return {
        "has_market_data": True,
        "image_current_price": img_current,
        "market_current_price": mkt_current,
        "current_price_error_pct": float(err_pct),
        "trend_correlation": corr,
        "match_score": float(match_score),
    }
