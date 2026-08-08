from __future__ import annotations

from dataclasses import dataclass
from math import asin, cos, log1p, radians, sin, sqrt


@dataclass(frozen=True)
class SurpriseInputs:
    distance_km: float
    novel_cell: bool
    recent_count: int
    baseline_count: int
    evidence_quality: float = 1.0
    climate_departure: float | None = None


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance between two WGS84 coordinate pairs in kilometres."""
    r = 6371.0088
    p1, p2 = radians(lat1), radians(lat2)
    dphi = radians(lat2 - lat1)
    dlambda = radians(lon2 - lon1)
    a = sin(dphi / 2) ** 2 + cos(p1) * cos(p2) * sin(dlambda / 2) ** 2
    return 2 * r * asin(sqrt(a))


def surprise_score(inputs: SurpriseInputs) -> float:
    """Return a bounded 0-100 occurrence-surprise score.

    The score intentionally describes *observational surprise*, not ecological causality.
    It combines geographic displacement, cell novelty, recent evidence volume and data
    quality. Optional climate departure can add context but cannot independently create
    a high-severity signal.
    """
    distance_component = min(max(inputs.distance_km, 0.0) / 500.0, 1.0)
    novelty_component = 1.0 if inputs.novel_cell else 0.0
    volume_component = min(log1p(max(inputs.recent_count, 0)) / log1p(20), 1.0)
    quality_component = min(max(inputs.evidence_quality, 0.0), 1.0)

    base = (
        0.45 * distance_component
        + 0.25 * novelty_component
        + 0.20 * volume_component
        + 0.10 * quality_component
    )

    if inputs.climate_departure is not None:
        climate_component = min(abs(inputs.climate_departure) / 3.0, 1.0)
        base = min(base + 0.05 * climate_component, 1.0)

    return round(base * 100.0, 1)


def severity(score: float) -> str:
    if score >= 80:
        return "exceptional"
    if score >= 65:
        return "high"
    if score >= 45:
        return "emerging"
    if score >= 25:
        return "watch"
    return "stable"


def evidence_quality(record_count: int, geospatial_issue_rate: float, coordinate_precision_m: float | None) -> float:
    """Simple evidence-quality score used as one feature in the surprise score."""
    volume = min(log1p(max(record_count, 0)) / log1p(30), 1.0)
    issue_factor = 1.0 - min(max(geospatial_issue_rate, 0.0), 1.0)
    if coordinate_precision_m is None:
        precision_factor = 0.75
    elif coordinate_precision_m <= 100:
        precision_factor = 1.0
    elif coordinate_precision_m <= 1000:
        precision_factor = 0.85
    elif coordinate_precision_m <= 10000:
        precision_factor = 0.65
    else:
        precision_factor = 0.4
    return round(0.45 * volume + 0.35 * issue_factor + 0.20 * precision_factor, 4)
