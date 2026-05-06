from dataclasses import dataclass
from typing import Dict

import cv2
import numpy as np


@dataclass
class ImageQualityResult:
    quality_score: float
    blur_score: float
    resolution_score: float
    has_chart_like_edges: bool
    warnings: list[str]


def read_image_bytes(image_bytes: bytes) -> np.ndarray:
    buffer = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("유효한 이미지 파일이 아닙니다.")
    return image


def assess_image_quality(image: np.ndarray) -> ImageQualityResult:
    h, w = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.Laplacian(gray, cv2.CV_64F).var()

    min_width_score = min(1.0, w / 900.0)
    min_height_score = min(1.0, h / 500.0)
    resolution_score = (min_width_score + min_height_score) / 2
    blur_score = min(1.0, blur / 300.0)

    edges = cv2.Canny(gray, 60, 180)
    edge_density = float(np.count_nonzero(edges)) / edges.size
    has_chart_like_edges = edge_density > 0.02

    quality_score = max(0.0, min(1.0, 0.5 * resolution_score + 0.5 * blur_score))
    warnings: list[str] = []

    if resolution_score < 0.65:
        warnings.append("해상도가 낮아 추출 정확도가 떨어질 수 있습니다.")
    if blur_score < 0.45:
        warnings.append("이미지가 흐릿해 OCR 및 차트 복원이 어려울 수 있습니다.")
    if not has_chart_like_edges:
        warnings.append("차트 영역을 식별하기 어려운 이미지입니다.")

    return ImageQualityResult(
        quality_score=quality_score,
        blur_score=blur_score,
        resolution_score=resolution_score,
        has_chart_like_edges=has_chart_like_edges,
        warnings=warnings,
    )
