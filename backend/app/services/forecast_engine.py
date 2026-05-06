from dataclasses import dataclass

from app.services.analysis_engine import AnalysisResult


@dataclass
class ForecastOutput:
    base_price: float
    low_price: float
    high_price: float
    expected_return: float
    direction: str
    confidence: float
    explanation: str


def _horizon_adjustment(horizon: str) -> tuple[float, float]:
    if horizon == "3m":
        return 1.0, 0.10
    if horizon == "6m":
        return 0.85, 0.16
    return 0.65, 0.24


def run_forecast(
    current_price: float,
    analysis: AnalysisResult,
    image_quality: float,
    extraction_confidence: float,
    ocr_confidence: float,
) -> dict[str, ForecastOutput]:
    base_signal = (
        (0.38 * analysis.trend_score)
        + (0.28 * analysis.momentum_score)
        + (0.20 * (0.2 if analysis.trend == "uptrend" else -0.2 if analysis.trend == "downtrend" else 0.0))
        - (0.22 * analysis.volatility_risk)
        - (0.12 * analysis.overheat_risk)
    )

    out: dict[str, ForecastOutput] = {}
    for horizon in ["3m", "6m", "1y"]:
        horizon_weight, band = _horizon_adjustment(horizon)
        expected_return = max(-0.45, min(0.65, base_signal * horizon_weight))
        base_price = current_price * (1 + expected_return)
        low_price = base_price * (1 - band)
        high_price = base_price * (1 + band)
        direction = "up" if expected_return > 0.02 else "down" if expected_return < -0.02 else "sideways"

        horizon_risk = 0.1 if horizon == "3m" else 0.2 if horizon == "6m" else 0.35
        confidence = (
            0.25 * image_quality
            + 0.20 * ocr_confidence
            + 0.25 * extraction_confidence
            + 0.20 * (1 - abs(expected_return - base_signal))
            - 0.10 * horizon_risk
        )
        confidence = float(max(0.1, min(0.95, confidence)))

        explanation = (
            f"{horizon.upper()} 구간은 {direction} 가능성이 상대적으로 높습니다. "
            f"변동성 리스크를 반영해 ±{int(band * 100)}% 범위를 제시합니다."
        )

        out[horizon] = ForecastOutput(
            base_price=float(base_price),
            low_price=float(low_price),
            high_price=float(high_price),
            expected_return=float(expected_return),
            direction=direction,
            confidence=confidence,
            explanation=explanation,
        )

    return out
