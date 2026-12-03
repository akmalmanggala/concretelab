"""Unit & integration tests for src.prediction_service.

Owner: Person 2 (Inference & Validation Engineer) — Task P2-05
Covers: TC01, TC02 (parity), TC03, TC04, TC05, TC06, TC07, TC09, and P2-07 compare_predictions.
"""

import math
from pathlib import Path

import pytest

from src.prediction_service import (
    DEFAULT_ARTIFACT_PATH,
    FEATURE_ORDER,
    clear_model_cache,
    compare_predictions,
    load_model,
    predict_strength,
    validate_payload,
)

GOLDEN_SAMPLE = {
    "Cement": 152.7,
    "Slag": 144.7,
    "FlyAsh": 0.0,
    "Water": 178.1,
    "Superplasticizer": 8.0,
    "CoarseAgg": 999.7,
    "FineAgg": 822.2,
    "Age": 28,
}
GOLDEN_EXPECTED_MPA = 21.007599999999993
GOLDEN_TOLERANCE = 1e-8


def test_feature_order_has_eight_fixed_keys() -> None:
    assert FEATURE_ORDER == [
        "Cement",
        "Slag",
        "FlyAsh",
        "Water",
        "Superplasticizer",
        "CoarseAgg",
        "FineAgg",
        "Age",
    ]


def test_tc01_and_golden_sample_parity() -> None:
    """TC01 & P1 parity: valid 8-feature golden sample matches 21.0076 MPa within 1e-8."""
    result = predict_strength(GOLDEN_SAMPLE)
    assert isinstance(result, float)
    assert math.isfinite(result)
    assert abs(result - GOLDEN_EXPECTED_MPA) <= GOLDEN_TOLERANCE


def test_payload_key_order_does_not_affect_prediction() -> None:
    """Reordered dict keys must still align columns to FEATURE_ORDER and produce exact parity."""
    shuffled = {
        "Age": 28,
        "FineAgg": 822.2,
        "CoarseAgg": 999.7,
        "Superplasticizer": 8.0,
        "Water": 178.1,
        "FlyAsh": 0.0,
        "Slag": 144.7,
        "Cement": 152.7,
    }
    result = predict_strength(shuffled)
    assert abs(result - GOLDEN_EXPECTED_MPA) <= GOLDEN_TOLERANCE


def test_tc07_zero_optional_admixtures_accepted() -> None:
    """TC07: Slag, FlyAsh, and Superplasticizer equal to 0 must be accepted."""
    sample = {
        "Cement": 540.0,
        "Slag": 0.0,
        "FlyAsh": 0.0,
        "Water": 162.0,
        "Superplasticizer": 0.0,
        "CoarseAgg": 1040.0,
        "FineAgg": 676.0,
        "Age": 28,
    }
    result = predict_strength(sample)
    assert isinstance(result, float)
    assert result > 0.0


def test_tc03_missing_field_raises_value_error() -> None:
    """TC03: Missing required field raises descriptive ValueError."""
    incomplete = dict(GOLDEN_SAMPLE)
    del incomplete["Water"]
    with pytest.raises(ValueError, match="Water"):
        predict_strength(incomplete)


@pytest.mark.parametrize("bad_payload", [None, [], "Cement", 123])
def test_tc03_non_mapping_payload_raises_value_error(bad_payload: object) -> None:
    with pytest.raises(ValueError, match="dictionary"):
        validate_payload(bad_payload)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "bad_value",
    ["152.7", "abc", None, True, False, float("nan"), float("inf"), float("-inf")],
)
def test_tc04_non_numeric_or_non_finite_material_raises_value_error(bad_value: object) -> None:
    """TC04: String, bool, None, NaN, and Inf are rejected with ValueError."""
    payload = dict(GOLDEN_SAMPLE)
    payload["Cement"] = bad_value
    with pytest.raises(ValueError):
        predict_strength(payload)


@pytest.mark.parametrize(
    "field",
    ["Cement", "Slag", "FlyAsh", "Water", "Superplasticizer", "CoarseAgg", "FineAgg"],
)
def test_tc05_negative_material_raises_value_error(field: str) -> None:
    """TC05: Any negative material quantity is rejected."""
    payload = dict(GOLDEN_SAMPLE)
    payload[field] = -0.1
    with pytest.raises(ValueError, match=field):
        predict_strength(payload)


@pytest.mark.parametrize("bad_age", [0, -1, -28, 28.5, 28.0, "28", None, True, float("nan")])
def test_tc06_invalid_age_raises_value_error(bad_age: object) -> None:
    """TC06: Age <= 0 or non-integer values are rejected."""
    payload = dict(GOLDEN_SAMPLE)
    payload["Age"] = bad_age
    with pytest.raises(ValueError, match="Age"):
        predict_strength(payload)


def test_tc09_missing_artifact_raises_file_not_found(tmp_path: Path) -> None:
    """TC09: Missing model artifact raises clear FileNotFoundError."""
    missing_path = tmp_path / "does_not_exist.joblib"
    with pytest.raises(FileNotFoundError, match="tidak ditemukan"):
        predict_strength(GOLDEN_SAMPLE, artifact_path=missing_path)


def test_model_is_cached_across_calls() -> None:
    """Artifact is loaded once and cached in memory without repeated disk I/O."""
    clear_model_cache()
    m1 = load_model(DEFAULT_ARTIFACT_PATH)
    m2 = load_model(DEFAULT_ARTIFACT_PATH)
    assert m1 is m2


def test_p2_07_compare_predictions() -> None:
    """P2-07: compare_predictions calls the model twice and computes exact delta (B - A)."""
    scenario_a = dict(GOLDEN_SAMPLE)
    scenario_b = dict(GOLDEN_SAMPLE)
    scenario_b["Age"] = 90

    comparison = compare_predictions(scenario_a, scenario_b)
    assert set(comparison.keys()) == {"prediction_a", "prediction_b", "delta"}
    assert abs(comparison["prediction_a"] - GOLDEN_EXPECTED_MPA) <= GOLDEN_TOLERANCE
    assert isinstance(comparison["prediction_b"], float)
    assert math.isclose(
        comparison["delta"],
        comparison["prediction_b"] - comparison["prediction_a"],
        abs_tol=1e-12,
    )
