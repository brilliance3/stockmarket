from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class AnalysisResult:
    trend: str
    trend_strength: str
    volatility: str
    support_levels: list[float]
    resistance_levels: list[float]
    momentum_score: float
    trend_score: float
    volatility_risk: float
    overheat_risk: float
    insight_summary: str
    insight_details: list[str]


def analyze_price_series(df: pd.DataFrame) -> AnalysisResult:
    closes = df["price"]
    returns = closes.pct_change().dropna()
    ma20 = closes.rolling(20).mean()
    ma50 = closes.rolling(50).mean()

    slope = np.polyfit(np.arange(len(closes)), closes.values, 1)[0]
    trend_score = float(np.tanh(slope / max(closes.mean(), 1e-6) * 180))
    momentum_score = float(((closes.iloc[-1] / closes.iloc[-20]) - 1.0) if len(closes) >= 20 else 0.0)
    vol = float(returns.std() * np.sqrt(252)) if not returns.empty else 0.0
    volatility_risk = min(1.0, vol * 4)

    max_30 = closes.tail(30).max()
    overheat_risk = float(max(0.0, (closes.iloc[-1] - max_30 * 0.95) / max(max_30, 1e-6)))

    q20, q35, q65, q80 = np.quantile(closes.values, [0.2, 0.35, 0.65, 0.8])
    support_levels = [float(q20), float(q35)]
    resistance_levels = [float(q65), float(q80)]

    if slope > 0:
        trend = "uptrend"
    elif slope < 0:
        trend = "downtrend"
    else:
        trend = "sideways"

    abs_score = abs(trend_score)
    trend_strength = "strong" if abs_score > 0.55 else "moderate" if abs_score > 0.25 else "weak"
    volatility = "high" if vol > 0.38 else "medium" if vol > 0.22 else "low"

    insight_summary = (
        "최근 추세는 상승 우위이며 변동성 관리가 중요합니다."
        if trend == "uptrend"
        else "하락 압력이 관찰되어 보수적 대응이 필요합니다."
        if trend == "downtrend"
        else "횡보 구간으로 방향성 확인이 필요합니다."
    )

    ma_state = "정배열" if ma20.iloc[-1] > ma50.iloc[-1] else "역배열"
    insight_details = [
        f"추세는 {trend} / 강도는 {trend_strength}로 판단됩니다.",
        f"연환산 변동성은 {vol:.2f}로 {volatility} 수준입니다.",
        f"이동평균 구조는 {ma_state} 상태입니다.",
        f"주요 지지선 후보는 {support_levels[0]:.2f}, {support_levels[1]:.2f} 입니다.",
        f"주요 저항선 후보는 {resistance_levels[0]:.2f}, {resistance_levels[1]:.2f} 입니다.",
    ]

    return AnalysisResult(
        trend=trend,
        trend_strength=trend_strength,
        volatility=volatility,
        support_levels=support_levels,
        resistance_levels=resistance_levels,
        momentum_score=momentum_score,
        trend_score=trend_score,
        volatility_risk=volatility_risk,
        overheat_risk=overheat_risk,
        insight_summary=insight_summary,
        insight_details=insight_details,
    )
