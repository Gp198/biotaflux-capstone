from common.surprise_logic import SurpriseInputs, evidence_quality, haversine_km, severity, surprise_score


def test_haversine_zero():
    assert haversine_km(38.7, -9.1, 38.7, -9.1) == 0


def test_surprise_score_is_bounded():
    score = surprise_score(SurpriseInputs(distance_km=5000, novel_cell=True, recent_count=999, baseline_count=1, evidence_quality=2))
    assert 0 <= score <= 100


def test_strong_novel_signal_is_high_priority():
    score = surprise_score(SurpriseInputs(distance_km=900, novel_cell=True, recent_count=15, baseline_count=100, evidence_quality=0.9))
    assert score >= 65
    assert severity(score) in {"high", "exceptional"}


def test_low_signal_stays_low():
    score = surprise_score(SurpriseInputs(distance_km=10, novel_cell=False, recent_count=1, baseline_count=100, evidence_quality=0.6))
    assert score < 45


def test_evidence_quality_penalizes_bad_coordinates():
    good = evidence_quality(20, 0.0, 50)
    poor = evidence_quality(20, 0.5, 50000)
    assert good > poor
