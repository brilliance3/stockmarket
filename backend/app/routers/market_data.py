from fastapi import APIRouter, Query

from app.services.market_data_service import get_market_data

router = APIRouter(prefix="/market-data", tags=["market-data"])


@router.get("/{symbol}")
async def market_data(symbol: str, outputsize: str = Query(default="compact")) -> dict:
    try:
        df = await get_market_data(symbol=symbol, outputsize=outputsize)
    except Exception as exc:
        return {
            "symbol": symbol.upper(),
            "interval": "daily",
            "count": 0,
            "data": [],
            "error": str(exc),
        }

    return {
        "symbol": symbol.upper(),
        "interval": "daily",
        "count": int(len(df)),
        "data": [
            {
                "date": row["date"].strftime("%Y-%m-%d"),
                "open": float(row["open"]),
                "high": float(row["high"]),
                "low": float(row["low"]),
                "close": float(row["close"]),
                "volume": float(row["volume"]),
            }
            for _, row in df.tail(365).iterrows()
        ],
    }
