from __future__ import annotations

import numpy as np
import pandas as pd


def run_eda(df: pd.DataFrame) -> dict:
    prices = df["price"].astype(float)
    returns = prices.pct_change().dropna()

    if returns.empty:
        returns = pd.Series([0.0])

    q1 = prices.quantile(0.25)
    q3 = prices.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - (1.5 * iqr)
    upper = q3 + (1.5 * iqr)
    outlier_count = int(((prices < lower) | (prices > upper)).sum())

    rolling_vol = returns.rolling(20).std().dropna()
    vol_value = float(rolling_vol.iloc[-1]) if not rolling_vol.empty else float(returns.std())

    # Split 6M window into 3 equal buckets to expose phase-wise behavior.
    chunks = np.array_split(prices.values, 3)
    phase_returns = []
    for idx, chunk in enumerate(chunks, start=1):
        if len(chunk) < 2:
            phase_returns.append({"phase": f"phase_{idx}", "return_pct": 0.0})
            continue
        phase_ret = ((chunk[-1] / chunk[0]) - 1.0) * 100
        phase_returns.append({"phase": f"phase_{idx}", "return_pct": float(phase_ret)})

    drawdown = (prices / prices.cummax()) - 1.0

    return {
        "descriptive_stats": {
            "mean": float(prices.mean()),
            "median": float(prices.median()),
            "std": float(prices.std()),
            "min": float(prices.min()),
            "max": float(prices.max()),
            "q1": float(q1),
            "q3": float(q3),
            "iqr": float(iqr),
        },
        "return_distribution": {
            "daily_mean": float(returns.mean()),
            "daily_std": float(returns.std()),
            "skewness": float(returns.skew()),
            "kurtosis": float(returns.kurt()),
            "positive_days_ratio": float((returns > 0).mean()),
            "negative_days_ratio": float((returns < 0).mean()),
        },
        "risk_metrics": {
            "max_drawdown": float(drawdown.min()),
            "rolling_volatility_20d": vol_value,
            "outlier_count_iqr": outlier_count,
        },
        "phase_analysis": phase_returns,
        "eda_summary": [
            f"평균 가격은 {prices.mean():.2f}, 중앙값은 {prices.median():.2f} 입니다.",
            f"일간 수익률 표준편차는 {returns.std():.4f} 수준입니다.",
            f"IQR 기준 이상치 포인트는 {outlier_count}개로 탐지되었습니다.",
        ],
    }
