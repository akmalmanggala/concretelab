"""Automated UI tests for ConcreteLab Streamlit application using AppTest."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "streamlit_app" / "app.py")


def _get_button(at: AppTest, label: str):
    for btn in at.button:
        if btn.label == label:
            return btn
    raise AssertionError(f"Button '{label}' not found")


def test_streamlit_initial_render():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert not at.exception
    assert at.session_state["mix_Cement"] == 300.0
    assert at.session_state["mix_Age"] == 28
    assert at.session_state["target_mpa"] == 30
    assert at.session_state["prediction_output"] is None


def test_streamlit_load_golden_sample_and_submit():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    _get_button(at, "Load golden sample").click().run()
    assert not at.exception
    assert at.session_state["mix_Cement"] == 152.7
    assert at.session_state["mix_Slag"] == 144.7
    assert at.session_state["mix_Age"] == 28
    assert len(at.toast) == 1

    _get_button(at, "Submit").click().run()
    assert not at.exception
    output = at.session_state["prediction_output"]
    assert output is not None
    assert round(output["predicted_mpa"], 2) == 21.01
    assert any("21.01" in m.value for m in at.markdown)


def test_streamlit_invalid_age_shows_error():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    at.number_input(key="mix_Age").set_value(0)
    _get_button(at, "Submit").click().run()

    assert not at.exception
    assert at.session_state["prediction_output"] is None
    assert len(at.error) == 1
    assert "Age" in at.error[0].value


def test_streamlit_reset_restores_defaults():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    _get_button(at, "Load golden sample").click().run()
    _get_button(at, "Submit").click().run()
    assert at.session_state["prediction_output"] is not None

    _get_button(at, "Reset").click().run()
    assert not at.exception
    assert at.session_state["mix_Cement"] == 300.0
    assert at.session_state["mix_Age"] == 28
    assert at.session_state["prediction_output"] is None


def test_streamlit_compare_scenarios():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    _get_button(at, "Bandingkan skenario").click().run()
    assert not at.exception
    assert len(at.metric) == 3
    labels = [m.label for m in at.metric]
    assert labels == ["Skenario A", "Skenario B", "Delta (B - A)"]
