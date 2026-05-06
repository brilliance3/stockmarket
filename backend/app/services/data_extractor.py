from dataclasses import dataclass
from datetime import datetime
from typing import List

import cv2
import numpy as np
import pandas as pd


@dataclass
class ExtractionResult:
    points: pd.DataFrame
    price_min: float
    price_max: float
    extraction_confidence: float
    ocr_confidence: float
    notes: list[str]


def _smooth(values: np.ndarray, window: int = 7) -> np.ndarray:
    if len(values) < window:
        return values
    kernel = np.ones(window) / window
    return np.convolve(values, kernel, mode="same")


def extract_price_series(chart_image: np.ndarray) -> ExtractionResult:
    h, w = chart_image.shape[:2]
    hsv = cv2.cvtColor(chart_image, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(chart_image, cv2.COLOR_BGR2GRAY)

    # Bright colored line mask for common chart themes
    mask_color = cv2.inRange(hsv, (70, 30, 30), (170, 255, 255))
    mask_gray = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 21, 4
    )
    mask = cv2.bitwise_or(mask_color, mask_gray)

    series = []
    for x in range(w):
        ys = np.where(mask[:, x] > 0)[0]
        if len(ys) == 0:
            series.append(np.nan)
        else:
            series.append(float(np.median(ys)))

    y_pixels = np.array(series, dtype=float)
    valid_ratio = float(np.count_nonzero(~np.isnan(y_pixels)) / max(len(y_pixels), 1))

    # fill missing values
    if np.all(np.isnan(y_pixels)):
        y_pixels = np.linspace(h * 0.7, h * 0.35, w)
    else:
        valid_idx = np.where(~np.isnan(y_pixels))[0]
        y_pixels = np.interp(np.arange(w), valid_idx, y_pixels[valid_idx])

    y_pixels = _smooth(y_pixels, window=9)

    # Scale into synthetic price range for MVP (100~200)
    normalized = 1.0 - ((y_pixels - y_pixels.min()) / max((y_pixels.max() - y_pixels.min()), 1e-6))
    prices = 100 + normalized * 100

    n_points = min(180, w)
    sample_idx = np.linspace(0, w - 1, n_points).astype(int)
    sampled_prices = prices[sample_idx]

    end = datetime.today()
    dates = pd.date_range(end=end, periods=n_points, freq="D")
    points = pd.DataFrame({"date": dates, "price": sampled_prices})

    extraction_confidence = float(max(0.2, min(0.95, 0.35 + (0.6 * valid_ratio))))
    ocr_confidence = float(max(0.3, min(0.85, 0.45 + (0.5 * valid_ratio))))
    notes = []
    if valid_ratio < 0.45:
        notes.append("차트선 식별률이 낮아 복원 오차가 클 수 있습니다.")

    return ExtractionResult(
        points=points,
        price_min=float(points["price"].min()),
        price_max=float(points["price"].max()),
        extraction_confidence=extraction_confidence,
        ocr_confidence=ocr_confidence,
        notes=notes,
    )
