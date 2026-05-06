from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.models.schemas import AnalysisResponse
from app.services.analysis_engine import analyze_price_series
from app.services.chart_detector import detect_chart_region
from app.services.data_reconciliation_service import reconcile_image_and_market
from app.services.data_extractor import extract_price_series
from app.services.eda_engine import run_eda
from app.services.forecast_engine import run_forecast
from app.services.image_preprocessor import assess_image_quality, read_image_bytes
from app.services.market_data_service import get_market_data
from app.services.report_engine import build_markdown_report
from app.services.technical_indicator_service import compute_indicators
from app.utils.confidence_utils import overall_confidence

router = APIRouter()

@router.get("/health")
def api_health() -> dict:
    return {"status": "ok", "scope": "api"}


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_chart(
    image: UploadFile = File(...),
    symbol: str = Form(default="UNKNOWN"),
    mode: str = Form(default="basic"),
    save_result: bool = Form(default=False),
) -> AnalysisResponse:
    if image.content_type not in {"image/png", "image/jpeg", "image/jpg", "image/webp"}:
        raise HTTPException(status_code=400, detail="지원하지 않는 이미지 형식입니다.")

    image_bytes = await image.read()
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="이미지 최대 용량은 10MB 입니다.")

    try:
        decoded = read_image_bytes(image_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    quality = assess_image_quality(decoded)
    chart_img, chart_bbox, chart_confidence = detect_chart_region(decoded)
    extraction = extract_price_series(chart_img)

    extracted_points_df = extraction.points
    market_df = None
    market_payload = None
    indicators_payload = None
    reconciliation_payload = None
    market_error: str | None = None

    symbol_for_market = symbol.strip().upper()
    if symbol_for_market and symbol_for_market != "UNKNOWN":
        try:
            market_df = await get_market_data(symbol=symbol_for_market, outputsize="compact")
        except Exception as exc:
            market_error = str(exc)
        else:
            if not market_df.empty:
                market_payload = {
                    "symbol": symbol_for_market,
                    "interval": "daily",
                    "count": int(len(market_df)),
                    "data": [
                        {
                            "date": row["date"].strftime("%Y-%m-%d"),
                            "open": float(row["open"]),
                            "high": float(row["high"]),
                            "low": float(row["low"]),
                            "close": float(row["close"]),
                            "volume": float(row["volume"]),
                        }
                        for _, row in market_df.tail(180).iterrows()
                    ],
                }
                indicators_payload = compute_indicators(market_df.tail(365))
                reconciliation_payload = reconcile_image_and_market(extracted_points_df, market_df.tail(180))

    if market_df is not None and not market_df.empty:
        points_df = market_df.rename(columns={"close": "price"})[["date", "price"]].tail(180).reset_index(drop=True)
    else:
        points_df = extracted_points_df

    analysis = analyze_price_series(points_df)
    eda = run_eda(points_df)
    current_price = float(points_df["price"].iloc[-1])

    forecast = run_forecast(
        current_price=current_price,
        analysis=analysis,
        image_quality=quality.quality_score,
        extraction_confidence=extraction.extraction_confidence,
        ocr_confidence=extraction.ocr_confidence,
    )

    conf3m = forecast["3m"].confidence
    conf6m = forecast["6m"].confidence
    conf1y = forecast["1y"].confidence
    total_conf = overall_confidence(conf3m, conf6m, conf1y)
    if reconciliation_payload and reconciliation_payload.get("match_score") is not None:
        total_conf = max(0.0, min(1.0, (0.7 * total_conf) + (0.3 * reconciliation_payload["match_score"])))

    notes = quality.warnings + extraction.notes
    if market_df is not None and not market_df.empty:
        notes.append("Alpha Vantage 실제 OHLCV 데이터를 예측 기준 데이터로 적용했습니다.")
    elif symbol_for_market in {"", "UNKNOWN"}:
        notes.append("티커(symbol)가 없어 이미지 복원 데이터만 사용했습니다.")
    else:
        notes.append("Alpha Vantage 데이터를 가져오지 못해 이미지 복원 데이터로 분석했습니다.")
        if market_error:
            notes.append(f"Alpha Vantage 오류: {market_error}")
    analysis_id = f"analysis_{uuid4().hex[:10]}"
    if save_result:
        notes.append("현재 MVP는 인메모리 처리이며, 저장 기능은 추후 연동됩니다.")
    if mode == "advanced":
        notes.append("advanced 모드는 향후 외부 데이터 보정 단계에서 확장됩니다.")

    disclaimer = (
        "본 서비스의 분석 결과는 차트 이미지 기반의 참고용 정보이며, "
        "투자 권유, 투자 자문, 매수·매도 추천이 아닙니다. "
        "투자 판단과 책임은 사용자 본인에게 있습니다."
    )

    forecast_payload = {
        k: {
            "base_price": v.base_price,
            "low_price": v.low_price,
            "high_price": v.high_price,
            "expected_return": v.expected_return,
            "direction": v.direction,
            "confidence": v.confidence,
            "explanation": v.explanation,
        }
        for k, v in forecast.items()
    }
    analysis_payload = {
        "trend": analysis.trend,
        "trend_strength": analysis.trend_strength,
        "volatility": analysis.volatility,
        "support_levels": analysis.support_levels,
        "resistance_levels": analysis.resistance_levels,
        "insight_summary": analysis.insight_summary,
        "overall_confidence": total_conf,
        "generated_at": datetime.utcnow().isoformat() + "Z",
    }
    markdown_report = build_markdown_report(
        symbol=symbol,
        current_price=current_price,
        analysis=analysis_payload,
        eda=eda,
        forecast=forecast_payload,
        disclaimer=disclaimer,
    )

    return AnalysisResponse(
        analysis_id=analysis_id,
        symbol=symbol,
        current_price=current_price,
        extraction={
            "period": "6M",
            "price_min": extraction.price_min,
            "price_max": extraction.price_max,
            "data_points_count": len(points_df),
            "extraction_confidence": extraction.extraction_confidence,
            "ocr_confidence": extraction.ocr_confidence,
            "image_quality_score": quality.quality_score,
            "chart_detection_confidence": chart_confidence,
            "chart_bbox": {
                "x": chart_bbox[0],
                "y": chart_bbox[1],
                "width": chart_bbox[2],
                "height": chart_bbox[3],
            },
            "warnings": notes,
        },
        analysis=analysis_payload,
        eda=eda,
        forecast=forecast_payload,
        report={"markdown": markdown_report},
        market_data=market_payload,
        reconciliation=reconciliation_payload,
        indicators=indicators_payload,
        charts={
            "reconstructed_chart_url": None,
            "analysis_chart_url": None,
            "forecast_chart_url": None,
            "result_card_url": None,
        },
        reconstructed_points=[
            {"date": d.strftime("%Y-%m-%d"), "price": float(p)}
            for d, p in zip(points_df["date"], points_df["price"])
        ],
        insight_details=analysis.insight_details,
        disclaimer=disclaimer,
    )
