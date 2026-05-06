from __future__ import annotations


def build_markdown_report(
    symbol: str,
    current_price: float,
    analysis: dict,
    eda: dict,
    forecast: dict,
    disclaimer: str,
) -> str:
    trend = analysis.get("trend", "unknown")
    strength = analysis.get("trend_strength", "unknown")
    volatility = analysis.get("volatility", "unknown")
    support = analysis.get("support_levels", [])
    resistance = analysis.get("resistance_levels", [])

    risk = eda.get("risk_metrics", {})
    ds = eda.get("descriptive_stats", {})
    rd = eda.get("return_distribution", {})

    def _fmt_price(value: float) -> str:
        return f"{value:,.2f}"

    lines = [
        "# 이미지 기반 주가 분석 리포트",
        "",
        "## 기본 정보",
        f"- 종목: {symbol}",
        f"- 현재가(복원): {_fmt_price(current_price)}",
        "",
        "## 추세 분석",
        f"- 추세: {trend}",
        f"- 추세 강도: {strength}",
        f"- 변동성 분류: {volatility}",
        f"- 지지선: {', '.join(_fmt_price(v) for v in support) if support else '-'}",
        f"- 저항선: {', '.join(_fmt_price(v) for v in resistance) if resistance else '-'}",
        "",
        "## EDA 핵심 지표",
        f"- 평균 / 중앙값: {_fmt_price(ds.get('mean', 0.0))} / {_fmt_price(ds.get('median', 0.0))}",
        f"- 표준편차: {ds.get('std', 0.0):.4f}",
        f"- 일간 평균수익률: {rd.get('daily_mean', 0.0) * 100:.3f}%",
        f"- 일간 수익률 표준편차: {rd.get('daily_std', 0.0) * 100:.3f}%",
        f"- 최대낙폭(MDD): {risk.get('max_drawdown', 0.0) * 100:.2f}%",
        f"- IQR 이상치 개수: {risk.get('outlier_count_iqr', 0)}",
        "",
        "## 예측 요약",
    ]

    for key in ["3m", "6m", "1y"]:
        pred = forecast.get(key, {})
        if not pred:
            continue
        lines.extend(
            [
                f"### {key.upper()}",
                f"- 기준 예측가: {_fmt_price(pred.get('base_price', 0.0))}",
                f"- 하단/상단: {_fmt_price(pred.get('low_price', 0.0))} ~ {_fmt_price(pred.get('high_price', 0.0))}",
                f"- 예상수익률: {pred.get('expected_return', 0.0) * 100:.2f}%",
                f"- 방향성: {pred.get('direction', 'unknown')}",
                f"- 신뢰도: {pred.get('confidence', 0.0) * 100:.1f}%",
                "",
            ]
        )

    lines.extend(["## 유의사항", disclaimer])
    return "\n".join(lines)
