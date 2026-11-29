"""Inference and input validation service for ConcreteLab.

Owner: Person 2 (Inference & Validation Engineer)
Tasks: P2-02, P2-03, P2-04, P2-07
Model Artifact: ml/artifacts/concrete_pipeline.joblib (RandomForestRegressor, 8 features)
"""

from collections.abc import Mapping
import math
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

FEATURE_ORDER: list[str] = [
    "Cement",
    "Slag",
    "FlyAsh",
    "Water",
    "Superplasticizer",
    "CoarseAgg",
    "FineAgg",
    "Age",
]

MATERIAL_FEATURES: tuple[str, ...] = tuple(FEATURE_ORDER[:-1])

DEFAULT_ARTIFACT_PATH: Path = (
    Path(__file__).resolve().parent.parent / "ml" / "artifacts" / "concrete_pipeline.joblib"
)

_MODEL_CACHE: dict[Path, Any] = {}


def clear_model_cache() -> None:
    """Clear the in-memory model cache (useful for testing)."""
    _MODEL_CACHE.clear()


def validate_payload(payload: Mapping[str, Any]) -> dict[str, float | int]:
    """Validate and normalize an 8-feature concrete mixture payload.

    Args:
        payload: Mapping containing all 8 required keys in FEATURE_ORDER.

    Returns:
        Dictionary ordered by FEATURE_ORDER with 7 non-negative floats and 1 positive int Age.

    Raises:
        ValueError: If payload structure, keys, types, finiteness, or value bounds are invalid.
    """
    if not isinstance(payload, Mapping):
        raise ValueError(
            "Input payload harus berupa dictionary yang memuat 8 fitur komposisi beton."
        )

    missing_keys = [key for key in FEATURE_ORDER if key not in payload]
    if missing_keys:
        raise ValueError(
            f"Field wajib tidak lengkap: {', '.join(missing_keys)}."
        )

    cleaned: dict[str, float | int] = {}

    for field in MATERIAL_FEATURES:
        raw_value = payload[field]
        if isinstance(raw_value, bool) or not isinstance(
            raw_value, (int, float, np.integer, np.floating)
        ):
            raise ValueError(
                f"Field '{field}' harus berupa angka (numerik), bukan {type(raw_value).__name__}."
            )

        numeric_value = float(raw_value)
        if not math.isfinite(numeric_value):
            raise ValueError(
                f"Field '{field}' harus berupa angka valid (tidak boleh NaN atau Inf)."
            )

        if numeric_value < 0.0:
            raise ValueError(
                f"Field '{field}' tidak boleh bernilai negatif (diterima: {numeric_value})."
            )

        cleaned[field] = numeric_value

    raw_age = payload["Age"]
    if isinstance(raw_age, bool) or not isinstance(raw_age, (int, np.integer)):
        raise ValueError(
            "Field 'Age' harus berupa bilangan bulat (integer) lebih dari 0 hari."
        )

    age_value = int(raw_age)
    if age_value <= 0:
        raise ValueError(
            f"Field 'Age' harus lebih dari 0 hari (diterima: {age_value})."
        )

    cleaned["Age"] = age_value
    return cleaned


def load_model(artifact_path: Path | str = DEFAULT_ARTIFACT_PATH) -> Any:
    """Load the serialized model artifact once and cache it in memory.

    Args:
        artifact_path: Path to the serialized joblib model artifact.

    Returns:
        Loaded scikit-learn estimator.

    Raises:
        FileNotFoundError: If the model artifact file does not exist.
        RuntimeError: If the artifact fails to deserialize.
    """
    resolved_path = Path(artifact_path).resolve()

    if resolved_path in _MODEL_CACHE:
        return _MODEL_CACHE[resolved_path]

    if not resolved_path.is_file():
        raise FileNotFoundError(
            f"File artifact model tidak ditemukan di '{resolved_path}'. "
            "Pastikan 'ml/artifacts/concrete_pipeline.joblib' tersedia."
        )

    try:
        model = joblib.load(resolved_path)
    except Exception as exc:
        raise RuntimeError(
            f"Gagal memuat artifact model dari '{resolved_path}'. "
            "Pastikan versi dependency sesuai (scikit-learn==1.6.1, joblib==1.6.0)."
        ) from exc

    _MODEL_CACHE[resolved_path] = model
    return model


def predict_strength(
    payload: Mapping[str, Any],
    artifact_path: Path | str = DEFAULT_ARTIFACT_PATH,
) -> float:
    """Predict concrete compressive strength (MPa) from 8 fixed features.

    Args:
        payload: Dictionary containing all 8 required keys in FEATURE_ORDER.
        artifact_path: Optional override path to the serialized model artifact.

    Returns:
        Estimated concrete compressive strength in MPa as a Python float.

    Raises:
        ValueError: If required fields are missing or fail validation.
        FileNotFoundError: If the model artifact is not found.
        RuntimeError: If model loading or inference fails unexpectedly.
    """
    cleaned = validate_payload(payload)
    model = load_model(artifact_path)

    input_df = pd.DataFrame([cleaned], columns=FEATURE_ORDER)
    raw_prediction = model.predict(input_df)
    prediction = float(raw_prediction[0])

    if not math.isfinite(prediction):
        raise RuntimeError("Model menghasilkan prediksi yang tidak valid (NaN/Inf).")

    return prediction


def compare_predictions(
    payload_a: Mapping[str, Any],
    payload_b: Mapping[str, Any],
    artifact_path: Path | str = DEFAULT_ARTIFACT_PATH,
) -> dict[str, float]:
    """Compare predicted strength between two concrete mixture scenarios (Task P2-07).

    Calls the same saved ML model twice without hidden heuristics or optimization.

    Args:
        payload_a: First concrete mixture payload (Scenario A).
        payload_b: Second concrete mixture payload (Scenario B).
        artifact_path: Optional override path to the serialized model artifact.

    Returns:
        Dictionary containing 'prediction_a', 'prediction_b', and 'delta' (B - A) in MPa.
    """
    prediction_a = predict_strength(payload_a, artifact_path=artifact_path)
    prediction_b = predict_strength(payload_b, artifact_path=artifact_path)
    return {
        "prediction_a": prediction_a,
        "prediction_b": prediction_b,
        "delta": prediction_b - prediction_a,
    }
