from __future__ import annotations

import pandas as pd


def _ema(series: pd.Series, span: int) -> pd.Series:
    return series.ewm(span=span, adjust=False).mean()


def compute_indicators(df: pd.DataFrame) -> dict:
    if df.empty:
        return {}

    close = df["close"].astype(float)
    sma20 = close.rolling(20).mean()
    sma60 = close.rolling(60).mean()

    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, 1e-9)
    rsi14 = 100 - (100 / (1 + rs))

    ema12 = _ema(close, 12)
    ema26 = _ema(close, 26)
    macd_line = ema12 - ema26
    signal = _ema(macd_line, 9)
    hist = macd_line - signal

    mid = close.rolling(20).mean()
    std = close.rolling(20).std()
    upper = mid + (2 * std)
    lower = mid - (2 * std)

    return {
        "latest": {
            "sma_20": float(sma20.iloc[-1]) if not pd.isna(sma20.iloc[-1]) else None,
            "sma_60": float(sma60.iloc[-1]) if not pd.isna(sma60.iloc[-1]) else None,
            "rsi_14": float(rsi14.iloc[-1]) if not pd.isna(rsi14.iloc[-1]) else None,
            "macd": float(macd_line.iloc[-1]) if not pd.isna(macd_line.iloc[-1]) else None,
            "macd_signal": float(signal.iloc[-1]) if not pd.isna(signal.iloc[-1]) else None,
            "macd_hist": float(hist.iloc[-1]) if not pd.isna(hist.iloc[-1]) else None,
            "bbands_upper": float(upper.iloc[-1]) if not pd.isna(upper.iloc[-1]) else None,
            "bbands_mid": float(mid.iloc[-1]) if not pd.isna(mid.iloc[-1]) else None,
            "bbands_lower": float(lower.iloc[-1]) if not pd.isna(lower.iloc[-1]) else None,
        }
    }
