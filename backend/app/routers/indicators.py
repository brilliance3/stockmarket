from fastapi import APIRouter, Query

from app.services.market_data_service import get_market_data
from app.services.technical_indicator_service import compute_indicators

router = APIRouter(prefix="/indicators", tags=["indicators"])


@router.get("/{symbol}")
async def indicators(symbol: str, outputsize: str = Query(default="compact")) -> dict:
    try:
        df = await get_market_data(symbol=symbol, outputsize=outputsize)
    except Exception as exc:
        return {
            "symbol": symbol.upper(),
            "indicators": {},
            "error": str(exc),
        }

    indicators_payload = compute_indicators(df)
    return {
        "symbol": symbol.upper(),
        "indicators": indicators_payload,
    }
