def overall_confidence(conf3m: float, conf6m: float, conf1y: float) -> float:
    weighted = (0.4 * conf3m) + (0.35 * conf6m) + (0.25 * conf1y)
    return float(max(0.0, min(1.0, weighted)))
