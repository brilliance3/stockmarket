from __future__ import annotations

import os
from typing import Any, Dict

import httpx

BASE_URL = "https://www.alphavantage.co/query"


class AlphaVantageService:
    def __init__(self) -> None:
        self.api_key = os.getenv("ALPHA_VANTAGE_API_KEY")

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    async def _request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        if not self.api_key:
            raise ValueError("ALPHA_VANTAGE_API_KEY is not set")
        merged = {**params, "apikey": self.api_key, "datatype": "json"}
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.get(BASE_URL, params=merged)
            resp.raise_for_status()
            data = resp.json()
        if "Error Message" in data:
            raise ValueError(data["Error Message"])
        if "Note" in data:
            raise ValueError(data["Note"])
        if "Information" in data:
            raise ValueError(data["Information"])
        return data

    async def get_daily(self, symbol: str, outputsize: str = "compact") -> Dict[str, Any]:
        return await self._request(
            {
                "function": "TIME_SERIES_DAILY",
                "symbol": symbol,
                "outputsize": outputsize,
            }
        )

    async def get_indicator(
        self,
        symbol: str,
        function_name: str,
        interval: str = "daily",
        time_period: int = 14,
        series_type: str = "close",
    ) -> Dict[str, Any]:
        return await self._request(
            {
                "function": function_name,
                "symbol": symbol,
                "interval": interval,
                "time_period": time_period,
                "series_type": series_type,
            }
        )
