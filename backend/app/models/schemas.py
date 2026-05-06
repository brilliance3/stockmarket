from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class ForecastPeriod(BaseModel):
    base_price: float
    low_price: float
    high_price: float
    expected_return: float
    direction: str
    confidence: float
    explanation: str


class AnalysisResponse(BaseModel):
    success: bool = True
    analysis_id: str
    symbol: str
    current_price: float
    extraction: Dict[str, Any]
    analysis: Dict[str, Any]
    eda: Dict[str, Any]
    forecast: Dict[str, ForecastPeriod]
    report: Dict[str, Any]
    market_data: Optional[Dict[str, Any]] = None
    reconciliation: Optional[Dict[str, Any]] = None
    indicators: Optional[Dict[str, Any]] = None
    charts: Dict[str, Optional[str]]
    reconstructed_points: List[Dict[str, Any]]
    insight_details: List[str]
    disclaimer: str
