from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pathlib import Path

from app.routers.analyze import router as analyze_router
from app.routers.indicators import router as indicators_router
from app.routers.market_data import router as market_data_router


BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

app = FastAPI(
    title="ChartVision Forecast API",
    description="Image-based stock chart extraction, analysis, and forecasting API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyze_router, prefix="/api")
app.include_router(market_data_router, prefix="/api")
app.include_router(indicators_router, prefix="/api")


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}
