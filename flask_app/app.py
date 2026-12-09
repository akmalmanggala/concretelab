"""ConcreteLab — Flask Web Application.

Porting lengkap dari Streamlit UI ke arsitektur client-server Flask
dengan memanfaatkan service inference pada src/prediction_service.py.
"""

from collections.abc import Mapping
import sys
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template, request

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.prediction_service import compare_predictions, predict_strength

AGES: list[int] = [1, 3, 7, 14, 28, 56, 90]
TARGET_OPTIONS: list[int] = [20, 25, 30, 35, 40, 50]

FIELDS: list[tuple[str, str, str, float, float, float | int]] = [
    ("Cement", "Semen", "kg/m³", 102.0, 540.0, 300.0),
    ("Slag", "Blast furnace slag", "kg/m³", 0.0, 359.4, 0.0),
    ("FlyAsh", "Fly ash", "kg/m³", 0.0, 200.1, 0.0),
    ("Water", "Air", "kg/m³", 121.8, 247.0, 180.0),
    ("Superplasticizer", "Superplasticizer", "kg/m³", 0.0, 32.2, 0.0),
    ("CoarseAgg", "Agregat kasar", "kg/m³", 801.0, 1145.0, 970.0),
    ("FineAgg", "Agregat halus", "kg/m³", 594.0, 992.6, 780.0),
    ("Age", "Umur pengujian", "hari", 1, 365, 28),
]

GOLDEN_SAMPLE: dict[str, float | int] = {
    "Cement": 152.7,
    "Slag": 144.7,
    "FlyAsh": 0.0,
    "Water": 178.1,
    "Superplasticizer": 8.0,
    "CoarseAgg": 999.7,
    "FineAgg": 822.2,
    "Age": 28,
}

app = Flask(__name__)


def _default_form_values() -> dict[str, float | int]:
    """Return default values for the 8 mix features and target MPa."""
    values: dict[str, float | int] = {key: default for key, _, _, _, _, default in FIELDS}
    values["target_mpa"] = 30
    return values


def _default_compare_values(base_values: Mapping[str, Any]) -> dict[str, float | int]:
    """Return default Scenario A/B values derived from the current mix."""
    return {
        "a_cement": float(base_values.get("Cement", 300.0)),
        "a_water": float(base_values.get("Water", 180.0)),
        "a_age": int(float(base_values.get("Age", 28))),
        "b_cement": float(base_values.get("Cement", 300.0)) + 30.0,
        "b_water": float(base_values.get("Water", 180.0)),
        "b_age": int(float(base_values.get("Age", 28))),
    }


def _parse_number(raw: Any, field_label: str, as_int: bool = False) -> float | int:
    """Parse a form string into float or int with a clear Indonesian error."""
    if raw is None or str(raw).strip() == "":
        raise ValueError(f"Field '{field_label}' wajib diisi.")
    try:
        if as_int:
            val_float = float(str(raw).strip())
            if not val_float.is_integer():
                raise ValueError(
                    f"Field '{field_label}' harus berupa bilangan bulat (integer) lebih dari 0 hari."
                )
            return int(val_float)
        return float(str(raw).strip())
    except ValueError as exc:
        if "bilangan bulat" in str(exc):
            raise
        raise ValueError(f"Field '{field_label}' harus berupa angka yang valid.") from exc


def _parse_mix_payload(form_data: Mapping[str, Any]) -> dict[str, float | int]:
    """Extract and convert the 8 concrete mixture inputs from form data."""
    payload: dict[str, float | int] = {}
    for key, label, _, _, _, _ in FIELDS:
        payload[key] = _parse_number(form_data.get(key), label, as_int=(key == "Age"))
    return payload


def _find_out_of_range(payload: Mapping[str, float | int]) -> list[str]:
    """Return Indonesian labels for features outside the training min-max bounds."""
    flagged: list[str] = []
    for key, label, _, low, high, _ in FIELDS:
        val = payload.get(key)
        if val is not None and (val < low or val > high):
            flagged.append(label.lower())
    return flagged


def _build_prediction_output(
    payload: dict[str, float | int], target_mpa: int
) -> dict[str, Any]:
    """Run model inference for selected age and curing curve ages."""
    predicted_mpa = predict_strength(payload)
    curve_values = [predict_strength({**payload, "Age": age}) for age in AGES]
    out_of_range = _find_out_of_range(payload)

    binder = float(payload["Cement"]) + float(payload["Slag"]) + float(payload["FlyAsh"])
    wb_ratio = float(payload["Water"]) / binder if binder > 0 else None
    total_mass = sum(float(payload[key]) for key, _, _, _, _, _ in FIELDS if key != "Age")

    age_map: dict[int, float] = dict(zip(AGES, curve_values))
    selected_age = int(payload["Age"])
    age_map[selected_age] = predicted_mpa
    chart_points = [
        {
            "age": age,
            "label": f"{age}d",
            "mpa": round(val, 4),
            "selected": age == selected_age,
        }
        for age, val in sorted(age_map.items(), key=lambda item: item[0])
    ]

    s28 = curve_values[AGES.index(28)]
    meets_target = s28 >= target_mpa

    return {
        "predicted_mpa": predicted_mpa,
        "age": selected_age,
        "target_mpa": target_mpa,
        "s28": s28,
        "meets_target": meets_target,
        "wb_ratio": wb_ratio,
        "total_mass": total_mass,
        "out_of_range": out_of_range,
        "chart_points": chart_points,
    }


def _render_page(
    form_values: Mapping[str, Any],
    output: dict[str, Any] | None = None,
    error_message: str | None = None,
    compare_values: Mapping[str, Any] | None = None,
    compare_result: dict[str, float] | None = None,
    compare_error: str | None = None,
    compare_open: bool = False,
    toast_message: str | None = None,
    status_code: int = 200,
):
    """Render the main ConcreteLab page with consistent template context."""
    if compare_values is None:
        compare_values = _default_compare_values(form_values)

    return (
        render_template(
            "index.html",
            fields=FIELDS,
            target_options=TARGET_OPTIONS,
            golden_sample=GOLDEN_SAMPLE,
            defaults=_default_form_values(),
            form_values=form_values,
            output=output,
            error_message=error_message,
            compare_values=compare_values,
            compare_result=compare_result,
            compare_error=compare_error,
            compare_open=compare_open,
            toast_message=toast_message,
        ),
        status_code,
    )


@app.route("/", methods=["GET"])
def index():
    """Render initial ConcreteLab form with default values."""
    return _render_page(_default_form_values())


@app.route("/predict", methods=["POST"])
def predict():
    """Handle mix design form submission, reset, or golden sample load."""
    action = request.form.get("action", "submit")

    if action == "reset":
        return _render_page(_default_form_values())

    if action == "golden":
        values = {**GOLDEN_SAMPLE, "target_mpa": int(request.form.get("target_mpa", 30))}
        return _render_page(values, toast_message="Golden sample values loaded.")

    form_values: dict[str, Any] = {
        key: request.form.get(key, default) for key, _, _, _, _, default in FIELDS
    }
    try:
        target_mpa = int(request.form.get("target_mpa", 30))
    except ValueError:
        target_mpa = 30
    form_values["target_mpa"] = target_mpa

    try:
        payload = _parse_mix_payload(request.form)
        output = _build_prediction_output(payload, target_mpa)
        return _render_page(payload | {"target_mpa": target_mpa}, output=output)
    except (ValueError, FileNotFoundError, RuntimeError) as err:
        return _render_page(form_values, error_message=str(err), status_code=400)


@app.route("/compare", methods=["POST"])
def compare():
    """Handle Scenario A vs Scenario B comparison form submission."""
    form_values: dict[str, Any] = {
        key: request.form.get(key, default) for key, _, _, _, _, default in FIELDS
    }
    try:
        target_mpa = int(request.form.get("target_mpa", 30))
    except ValueError:
        target_mpa = 30
    form_values["target_mpa"] = target_mpa

    compare_values = {
        "a_cement": request.form.get("a_cement", ""),
        "a_water": request.form.get("a_water", ""),
        "a_age": request.form.get("a_age", ""),
        "b_cement": request.form.get("b_cement", ""),
        "b_water": request.form.get("b_water", ""),
        "b_age": request.form.get("b_age", ""),
    }

    try:
        base_payload = _parse_mix_payload(request.form)
        payload_a = {
            **base_payload,
            "Cement": _parse_number(compare_values["a_cement"], "Semen A"),
            "Water": _parse_number(compare_values["a_water"], "Air A"),
            "Age": _parse_number(compare_values["a_age"], "Umur pengujian A", as_int=True),
        }
        payload_b = {
            **base_payload,
            "Cement": _parse_number(compare_values["b_cement"], "Semen B"),
            "Water": _parse_number(compare_values["b_water"], "Air B"),
            "Age": _parse_number(compare_values["b_age"], "Umur pengujian B", as_int=True),
        }
        comp = compare_predictions(payload_a, payload_b)
        return _render_page(
            base_payload | {"target_mpa": target_mpa},
            compare_values=compare_values,
            compare_result=comp,
            compare_open=True,
        )
    except (ValueError, FileNotFoundError, RuntimeError) as err:
        return _render_page(
            form_values,
            compare_values=compare_values,
            compare_error=str(err),
            compare_open=True,
            status_code=400,
        )


@app.route("/api/predict", methods=["POST"])
def api_predict():
    """RESTful JSON endpoint for single prediction and curing curve."""
    data = request.get_json(silent=True)
    if not isinstance(data, Mapping):
        return jsonify({"error": "Request body harus berupa JSON object."}), 400

    try:
        target_mpa = int(data.get("target_mpa", 30))
        payload = {key: data[key] for key in [f[0] for f in FIELDS] if key in data}
        if len(payload) != len(FIELDS):
            # Delegate missing key error message to predict_strength
            predicted_mpa = predict_strength(data)
            return jsonify({"predicted_mpa": predicted_mpa})

        output = _build_prediction_output(payload, target_mpa)
        return jsonify(output)
    except (ValueError, FileNotFoundError, RuntimeError, TypeError) as err:
        return jsonify({"error": str(err)}), 400


@app.route("/api/compare", methods=["POST"])
def api_compare():
    """RESTful JSON endpoint for comparing two concrete mixture scenarios."""
    data = request.get_json(silent=True)
    if not isinstance(data, Mapping):
        return jsonify({"error": "Request body harus berupa JSON object."}), 400

    scenario_a = data.get("scenario_a")
    scenario_b = data.get("scenario_b")
    try:
        comp = compare_predictions(scenario_a, scenario_b)
        return jsonify(comp)
    except (ValueError, FileNotFoundError, RuntimeError, TypeError) as err:
        return jsonify({"error": str(err)}), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
