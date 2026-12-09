"""Tests for ConcreteLab Flask web application and JSON API endpoints."""

from flask_app.app import GOLDEN_SAMPLE, app


def test_index_get_renders_form():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Prediksi Kekuatan tekan beton" in html
    assert "Mix design" in html
    assert "Bandingkan dua skenario" in html


def test_predict_post_valid_renders_result_and_chart():
    client = app.test_client()
    form_data = {**{k: str(v) for k, v in GOLDEN_SAMPLE.items()}, "target_mpa": "30", "action": "submit"}
    response = client.post("/predict", data=form_data)
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "MPa" in html
    assert "rasio air/binder" in html
    assert "massa total campuran" in html
    assert "curing-chart" in html


def test_predict_post_golden_and_reset():
    client = app.test_client()
    golden_resp = client.post("/predict", data={"action": "golden", "target_mpa": "30"})
    assert golden_resp.status_code == 200
    assert "Golden sample values loaded." in golden_resp.get_data(as_text=True)

    reset_resp = client.post("/predict", data={"action": "reset"})
    assert reset_resp.status_code == 200
    assert "Isi input lalu submit untuk melihat estimasi." in reset_resp.get_data(as_text=True)


def test_predict_post_invalid_age_returns_400():
    client = app.test_client()
    bad_data = {**{k: str(v) for k, v in GOLDEN_SAMPLE.items()}, "Age": "0", "action": "submit"}
    response = client.post("/predict", data=bad_data)
    assert response.status_code == 400
    assert "Age" in response.get_data(as_text=True)


def test_compare_post_valid():
    client = app.test_client()
    form_data = {
        **{k: str(v) for k, v in GOLDEN_SAMPLE.items()},
        "target_mpa": "30",
        "a_cement": "300",
        "a_water": "180",
        "a_age": "28",
        "b_cement": "350",
        "b_water": "180",
        "b_age": "28",
    }
    response = client.post("/compare", data=form_data)
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Skenario A" in html
    assert "Skenario B" in html
    assert "Delta (B - A)" in html


def test_api_predict_and_compare_json():
    client = app.test_client()
    resp = client.post("/api/predict", json={**GOLDEN_SAMPLE, "target_mpa": 30})
    assert resp.status_code == 200
    data = resp.get_json()
    assert "predicted_mpa" in data
    assert isinstance(data["predicted_mpa"], float)
    assert len(data["chart_points"]) == 7

    comp_resp = client.post(
        "/api/compare",
        json={
            "scenario_a": GOLDEN_SAMPLE,
            "scenario_b": {**GOLDEN_SAMPLE, "Cement": 250.0},
        },
    )
    assert comp_resp.status_code == 200
    comp_data = comp_resp.get_json()
    assert "delta" in comp_data
