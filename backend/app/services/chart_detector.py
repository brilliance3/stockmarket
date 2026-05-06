from typing import Tuple

import cv2
import numpy as np


def detect_chart_region(image: np.ndarray) -> Tuple[np.ndarray, tuple[int, int, int, int], float]:
    h, w = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 50, 150)

    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    best_rect = None
    best_score = 0.0

    for contour in contours:
        x, y, cw, ch = cv2.boundingRect(contour)
        area = cw * ch
        if area < (w * h) * 0.08:
            continue
        aspect = cw / max(ch, 1)
        if not (1.2 <= aspect <= 4.5):
            continue
        score = area / (w * h)
        if score > best_score:
            best_score = score
            best_rect = (x, y, cw, ch)

    if best_rect is None:
        margin_x = int(w * 0.08)
        margin_y = int(h * 0.12)
        best_rect = (margin_x, margin_y, w - (2 * margin_x), h - (2 * margin_y))
        best_score = 0.35

    x, y, cw, ch = best_rect
    chart = image[y : y + ch, x : x + cw]
    return chart, best_rect, float(min(1.0, best_score * 2.3))
