"""ConcreteLab — Streamlit Web Application.

Owner: Person 3 (Streamlit & UX Engineer)
Tasks: P3-01 s.d. P3-08
"""

import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.prediction_service import compare_predictions, predict_strength

AGES = [1, 3, 7, 14, 28, 56, 90]
TARGET_OPTIONS = [20, 25, 30, 35, 40, 50]

FIELDS = [
    ("Cement", "Semen", "kg/m³", 102.0, 540.0, 300.0),
    ("Slag", "Blast furnace slag", "kg/m³", 0.0, 359.4, 0.0),
    ("FlyAsh", "Fly ash", "kg/m³", 0.0, 200.1, 0.0),
    ("Water", "Air", "kg/m³", 121.8, 247.0, 180.0),
    ("Superplasticizer", "Superplasticizer", "kg/m³", 0.0, 32.2, 0.0),
    ("CoarseAgg", "Agregat kasar", "kg/m³", 801.0, 1145.0, 970.0),
    ("FineAgg", "Agregat halus", "kg/m³", 594.0, 992.6, 780.0),
    ("Age", "Umur pengujian", "hari", 1, 365, 28),
]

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

PAGE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&display=swap');

:root {
    color-scheme: light;
    --cl-bg: #e8eaeb;
    --cl-text: #1a2026;
    --cl-muted: #5d6872;
    --cl-surface: #f8f9f9;
    --cl-border: #cdd2d6;
    --cl-border-strong: #aeb6bd;
    --cl-input-bg: #ffffff;
    --cl-hover: #eef0f2;
    --cl-popover-bg: #ffffff;
    --cl-popover-hover: #eef0f2;
    --cl-btn-bg: #1f2a33;
    --cl-btn-bg-hover: #2c3b47;
    --cl-btn-text: #ffffff;
    --cl-slab-bg: #1f2a33;
    --cl-slab-border: #1f2a33;
    --cl-slab-divider: #32414d;
    --cl-warn: #a86a00;
}

@media (prefers-color-scheme: dark) {
    :root {
        color-scheme: dark;
        --cl-bg: #0e1215;
        --cl-text: #e8ecef;
        --cl-muted: #98a4ae;
        --cl-surface: #161c21;
        --cl-border: #29323a;
        --cl-border-strong: #3e4a54;
        --cl-input-bg: #0b0f12;
        --cl-hover: #1e262d;
        --cl-popover-bg: #1a2127;
        --cl-popover-hover: #26313a;
        --cl-btn-bg: #f2c230;
        --cl-btn-bg-hover: #f7d255;
        --cl-btn-text: #14181b;
        --cl-slab-bg: #1c252c;
        --cl-slab-border: #2f3b44;
        --cl-slab-divider: #2f3b44;
        --cl-warn: #e0a33a;
    }
}

.stApp {
    background-color: var(--cl-bg);
    color: var(--cl-text);
    font-family: 'Barlow', system-ui, sans-serif;
}

[data-testid="stHeader"] {
    background-color: var(--cl-bg);
    color: var(--cl-text);
}

[data-testid="stHeader"] :is(button, a, span, p, div, label, svg) {
    color: var(--cl-text) !important;
}

[data-testid="stHeader"] button:hover {
    background-color: var(--cl-hover) !important;
}

.block-container {
    max-width: 1080px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stMarkdownContainer"] :where(p, li) {
    color: var(--cl-text);
}

[data-testid="stMetricValue"],
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: var(--cl-text);
}

.cl-title {
    font-family: 'Barlow', system-ui, sans-serif;
    font-weight: 700;
    font-size: 2.15rem;
    line-height: 1.15;
    letter-spacing: -0.02em;
    color: var(--cl-text);
    margin: 0 0 1rem 0;
}

.cl-sub {
    color: var(--cl-muted);
    font-size: 0.95rem;
    margin: 0 0 1.4rem 0;
    max-width: 64ch;
}

[data-testid="stColumn"] [data-testid="stVerticalBlock"] {
    gap: 0.75rem;
}

[data-testid="stForm"] {
    background-color: var(--cl-surface);
    border: 1px solid var(--cl-border);
    border-radius: 6px;
    padding: 1.25rem;
    margin-top: 0;
}

[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label {
    color: var(--cl-text);
}

[data-testid="stNumberInputContainer"],
[data-testid="stNumberInputContainer"] [data-baseweb="input"],
[data-testid="stNumberInputContainer"] [data-baseweb="base-input"],
[data-baseweb="input"],
[data-baseweb="base-input"],
[data-baseweb="select"] > div {
    background-color: var(--cl-input-bg) !important;
    border-color: var(--cl-border) !important;
    color: var(--cl-text) !important;
}

[data-baseweb="input"] input,
[data-baseweb="base-input"] input,
[data-testid="stNumberInputContainer"] input,
[data-baseweb="select"] div {
    color: var(--cl-text) !important;
    -webkit-text-fill-color: var(--cl-text) !important;
}

[data-baseweb="input"] input,
[data-baseweb="base-input"] input,
[data-testid="stNumberInputContainer"] input {
    background-color: transparent !important;
}

[data-testid="stSelectbox"] [data-baseweb="select"],
[data-testid="stSelectbox"] [data-baseweb="select"] div,
[data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]) * {
    background-color: var(--cl-input-bg) !important;
    border-radius: 8px;
}

[data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]),
[data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]) * {
    border-color: var(--cl-border) !important;
}

[data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]) * {
    color: var(--cl-text) !important;
    -webkit-text-fill-color: var(--cl-text) !important;
    opacity: 1 !important;
}

[data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]) svg {
    color: var(--cl-muted) !important;
    fill: var(--cl-muted) !important;
}

[data-baseweb="select"] input {
    background-color: transparent !important;
    color: var(--cl-text) !important;
    -webkit-text-fill-color: var(--cl-text) !important;
}

[data-baseweb="select"] svg {
    fill: var(--cl-muted) !important;
}

[data-baseweb="popover"] [data-baseweb="menu"],
[data-baseweb="popover"] ul {
    background-color: var(--cl-popover-bg);
    color: var(--cl-text);
}

[data-baseweb="popover"] li {
    color: var(--cl-text);
}

[data-baseweb="popover"] li:hover,
[data-baseweb="popover"] li[aria-selected="true"] {
    background-color: var(--cl-popover-hover);
}

[data-testid="stExpander"],
[data-testid="stExpander"] details,
[data-testid="stExpander"] summary {
    background-color: var(--cl-surface) !important;
    border-color: var(--cl-border) !important;
}

[data-testid="stExpander"] *,
[data-testid="stExpander"] hr {
    border-color: var(--cl-border) !important;
}

[data-testid="stExpander"] hr {
    background-color: var(--cl-border) !important;
}

[data-testid="stExpander"] summary:hover {
    background-color: var(--cl-hover) !important;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span {
    color: var(--cl-text) !important;
}

[data-testid="stExpander"] summary svg {
    color: var(--cl-muted) !important;
    fill: var(--cl-muted) !important;
}

.st-key-chart_card {
    background-color: var(--cl-surface);
    border: 1px solid var(--cl-border);
    border-radius: 6px;
    padding: 1.25rem;
}

[data-testid="stBaseButton-primaryFormSubmit"] {
    background-color: var(--cl-btn-bg);
    border: 1px solid var(--cl-btn-bg);
    color: var(--cl-btn-text);
    font-weight: 600;
}

[data-testid="stBaseButton-primaryFormSubmit"] p {
    color: inherit;
}

[data-testid="stBaseButton-primaryFormSubmit"]:hover {
    background-color: var(--cl-btn-bg-hover);
    border-color: var(--cl-btn-bg-hover);
    color: var(--cl-btn-text);
}

[data-testid="stBaseButton-secondaryFormSubmit"] {
    background-color: transparent;
    border: 1px solid var(--cl-border);
    color: var(--cl-muted);
    font-weight: 500;
}

[data-testid="stBaseButton-secondaryFormSubmit"] p {
    color: inherit;
}

[data-testid="stBaseButton-secondaryFormSubmit"]:hover {
    background-color: var(--cl-hover);
    border-color: var(--cl-border-strong);
    color: var(--cl-text);
}

[data-testid="InputInstructions"] {
    display: none;
}

[data-testid="stNumberInputStepDown"],
[data-testid="stNumberInputStepUp"] {
    display: none;
}

.cl-section-title {
    font-family: 'Barlow', system-ui, sans-serif;
    font-weight: 700;
    font-size: 1.2rem;
    color: var(--cl-text);
    margin: 0 0 0.75rem 0;
}

.cl-range-warn {
    color: var(--cl-warn);
    font-size: 0.78rem;
    margin-top: -0.5rem;
    margin-bottom: 0.5rem;
}

.cl-slab {
    background-color: var(--cl-slab-bg);
    border: 1px solid var(--cl-slab-border);
    color: #ffffff;
    border-radius: 6px;
    padding: 1.35rem 1.4rem;
    margin-top: 0;
    margin-bottom: 0.5rem;
}

.cl-big {
    font-family: 'Barlow', system-ui, sans-serif;
    font-weight: 700;
    font-size: 3.6rem;
    line-height: 1.05;
    letter-spacing: -0.02em;
    color: #f2c230;
}

.cl-big small {
    font-size: 1.6rem;
    color: #ffffff;
    margin-left: 0.35rem;
}

.cl-meta {
    color: #b8c2ca;
    font-size: 0.9rem;
    margin-top: 0.35rem;
}

.cl-badge {
    display: inline-block;
    margin-top: 0.9rem;
    padding: 0.28rem 0.75rem;
    border-radius: 4px;
    font-weight: 600;
    font-size: 0.88rem;
    color: #ffffff;
}

.cl-badge-ok {
    background-color: #2f9e5b;
}

.cl-badge-bad {
    background-color: #d9453b;
}

.cl-mix-metrics {
    display: flex;
    gap: 1rem;
    flex-wrap: wrap;
    margin-top: 0.85rem;
    padding-top: 0.75rem;
    border-top: 1px solid var(--cl-slab-divider);
    font-size: 0.85rem;
    color: #b8c2ca;
}

.cl-mix-metrics strong {
    color: #ffffff;
    font-weight: 600;
}

.cl-card {
    background-color: var(--cl-surface);
    border: 1px solid var(--cl-border);
    border-radius: 6px;
    padding: 1.25rem;
}

.cl-note {
    color: var(--cl-muted);
    font-size: 0.8rem;
    margin-top: 0.65rem;
    margin-bottom: 0;
}

@media (prefers-color-scheme: dark) {
    [data-testid="stNumberInputContainer"]:focus-within,
    [data-testid="stNumberInputContainer"] [data-baseweb="input"]:focus-within,
    [data-baseweb="input"]:focus-within,
    [data-baseweb="select"] > div:focus-within {
        border-color: #f2c230 !important;
        box-shadow: 0 0 0 1px #f2c230;
    }

    [data-testid="stBaseButton-primaryFormSubmit"] {
        box-shadow: 0 0 0 1px rgba(242, 194, 48, 0.25), 0 6px 18px rgba(242, 194, 48, 0.12);
    }

    .cl-slab {
        border-left: 4px solid #f2c230;
        padding-left: 1.25rem;
    }

    .cl-big {
        color: #f7cf4a;
    }

    .cl-badge {
        border: 1px solid transparent;
    }

    .cl-badge-ok {
        background-color: rgba(47, 158, 91, 0.16);
        border-color: rgba(111, 212, 154, 0.45);
        color: #7fdca7;
    }

    .cl-badge-bad {
        background-color: rgba(217, 69, 59, 0.16);
        border-color: rgba(255, 143, 134, 0.45);
        color: #ff9d95;
    }

    .cl-mix-metrics strong {
        color: #f1f4f6;
    }
}
</style>
"""


def init_state() -> None:
    for key, _, _, _, _, default in FIELDS:
        state_key = f"mix_{key}"
        if state_key not in st.session_state:
            st.session_state[state_key] = default
    if "target_mpa" not in st.session_state:
        st.session_state["target_mpa"] = 30
    if "prediction_output" not in st.session_state:
        st.session_state["prediction_output"] = None
    if "prediction_error" not in st.session_state:
        st.session_state["prediction_error"] = None
    if "golden_toast" not in st.session_state:
        st.session_state["golden_toast"] = False


def reset_mix() -> None:
    for key, _, _, _, _, default in FIELDS:
        st.session_state[f"mix_{key}"] = default
    st.session_state["target_mpa"] = 30
    st.session_state["prediction_output"] = None
    st.session_state["prediction_error"] = None
    st.session_state["golden_toast"] = False


def load_golden_sample() -> None:
    for key, value in GOLDEN_SAMPLE.items():
        st.session_state[f"mix_{key}"] = value
    st.session_state["prediction_output"] = None
    st.session_state["prediction_error"] = None
    st.session_state["golden_toast"] = True


def current_payload() -> dict[str, float | int]:
    return {key: st.session_state[f"mix_{key}"] for key, _, _, _, _, _ in FIELDS}


def find_out_of_range(payload: dict[str, float | int]) -> list[str]:
    flagged = []
    for key, label, _, low, high, _ in FIELDS:
        val = payload[key]
        if val is not None and (val < low or val > high):
            flagged.append(label.lower())
    return flagged


def build_curing_chart(
    curve_values: list[float],
    target: int,
    selected_age: int | None = None,
    selected_mpa: float | None = None,
) -> alt.Chart:
    age_map = dict(zip(AGES, curve_values))
    if selected_age is not None and selected_mpa is not None:
        age_map[int(selected_age)] = selected_mpa
    sorted_points = sorted(age_map.items(), key=lambda item: item[0])

    labels = [f"{age}d" for age, _ in sorted_points]
    values = [val for _, val in sorted_points]
    chart_df = pd.DataFrame(
        {
            "Curing age": labels,
            "Strength (MPa)": values,
            "Selected": [age == selected_age for age, _ in sorted_points],
        }
    )
    y_max = max(max(values), float(target)) * 1.15

    x_axis = alt.Axis(labelAngle=0, labelPadding=8, titlePadding=14)
    line = (
        alt.Chart(chart_df)
        .mark_line(color="#6f879b", strokeWidth=2.5)
        .encode(
            x=alt.X("Curing age:N", sort=labels, title="Curing age", axis=x_axis),
            y=alt.Y("Strength (MPa):Q", scale=alt.Scale(domain=[0, y_max]), title="MPa"),
        )
    )
    points = (
        alt.Chart(chart_df[chart_df["Selected"] == False])
        .mark_circle(color="#6f879b", size=75)
        .encode(
            x=alt.X("Curing age:N", sort=labels, axis=x_axis),
            y="Strength (MPa):Q",
            tooltip=[
                alt.Tooltip("Curing age:N", title="Age"),
                alt.Tooltip("Strength (MPa):Q", title="Predicted (MPa)", format=".2f"),
            ],
        )
    )
    selected_point = (
        alt.Chart(chart_df[chart_df["Selected"] == True])
        .mark_circle(color="#f2c230", stroke="#6f879b", strokeWidth=2.5, size=160)
        .encode(
            x=alt.X("Curing age:N", sort=labels, axis=x_axis),
            y="Strength (MPa):Q",
            tooltip=[
                alt.Tooltip("Curing age:N", title="Selected age"),
                alt.Tooltip("Strength (MPa):Q", title="Predicted (MPa)", format=".2f"),
            ],
        )
    )
    target_df = pd.DataFrame({"target": [float(target)], "label": [f"Target {target} MPa"]})
    rule = (
        alt.Chart(target_df)
        .mark_rule(color="#e0554b", strokeDash=[5, 4], strokeWidth=2)
        .encode(y="target:Q")
    )
    rule_label = (
        alt.Chart(target_df)
        .mark_text(align="left", baseline="bottom", dx=6, dy=-10, color="#e0554b", fontSize=11, fontWeight="bold")
        .encode(x=alt.value(0), y="target:Q", text="label:N")
    )

    return (
        (line + points + selected_point + rule + rule_label)
        .properties(height=270, padding={"top": 12, "bottom": 8})
        .configure(background="transparent")
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor="#7d8b97",
            titleColor="#7d8b97",
            gridColor="rgba(125, 139, 151, 0.25)",
            domainColor="rgba(125, 139, 151, 0.5)",
            tickColor="rgba(125, 139, 151, 0.5)",
        )
    )


st.set_page_config(
    page_title="ConcreteLab — Prediksi kekuatan beton",
    page_icon="🧱",
    layout="wide",
)

st.markdown(PAGE_CSS, unsafe_allow_html=True)
init_state()

if st.session_state["golden_toast"]:
    st.toast("Golden sample values loaded.", icon="✅")
    st.session_state["golden_toast"] = False

st.markdown('<h1 class="cl-title">Prediksi Kekuatan tekan beton</h1>', unsafe_allow_html=True)
# st.markdown(
#     '<p class="cl-sub">Enter a mix design to estimate compressive strength, '
#     "check it against a target grade, and see how strength develops with curing age.</p>",
#     unsafe_allow_html=True,
# )

left_col, right_col = st.columns([1, 1], gap="large", vertical_alignment="top")

with left_col:
    with st.form("mix_design_form", enter_to_submit=False):
        st.markdown('<div class="cl-section-title">Mix design</div>', unsafe_allow_html=True)
        col_a, col_b = st.columns(2)

        for idx, (key, label, unit, low, high, default) in enumerate(FIELDS):
            target_col = col_a if idx % 2 == 0 else col_b
            with target_col:
                if key == "Age":
                    st.number_input(
                        f"{label} ({unit})",
                        step=1,
                        key=f"mix_{key}",
                    )
                else:
                    st.number_input(
                        f"{label} ({unit})",
                        step=1.0,
                        format="%.2f",
                        key=f"mix_{key}",
                    )
                current_val = st.session_state[f"mix_{key}"]
                if current_val is not None and (current_val < low or current_val > high):
                    st.markdown(
                        f'<div class="cl-range-warn">Diluar batas training ({low:g}–{high:g}). '
                        "Prediksi mungkin tidak akurat</div>",
                        unsafe_allow_html=True,
                    )

        st.selectbox(
            "Target kekuatan pada umur 28 hari (MPa)",
            options=TARGET_OPTIONS,
            key="target_mpa",
        )

        submitted = st.form_submit_button("Submit", type="primary", use_container_width=True)
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            st.form_submit_button("Reset", type="secondary", on_click=reset_mix, use_container_width=True)
        with btn_col2:
            st.form_submit_button("Load golden sample", type="secondary", on_click=load_golden_sample, use_container_width=True)

    if submitted:
        payload = current_payload()
        target_mpa = int(st.session_state["target_mpa"])
        try:
            predicted_mpa = predict_strength(payload)
            curve_values = [predict_strength({**payload, "Age": age}) for age in AGES]
            out_of_range = find_out_of_range(payload)
            binder = payload["Cement"] + payload["Slag"] + payload["FlyAsh"]
            wb_ratio = payload["Water"] / binder if binder > 0 else None
            total_mass = sum(payload[key] for key, _, _, _, _, _ in FIELDS if key != "Age")
            st.session_state["prediction_output"] = {
                "predicted_mpa": predicted_mpa,
                "age": payload["Age"],
                "target_mpa": target_mpa,
                "curve_values": curve_values,
                "out_of_range": out_of_range,
                "wb_ratio": wb_ratio,
                "total_mass": total_mass,
            }
            st.session_state["prediction_error"] = None
        except (ValueError, FileNotFoundError, RuntimeError) as err:
            st.session_state["prediction_output"] = None
            st.session_state["prediction_error"] = str(err)

with right_col:
    output = st.session_state["prediction_output"]
    error_message = st.session_state["prediction_error"]

    if error_message:
        st.error(error_message)

    if output is None:
        st.markdown(
            '<div class="cl-slab"><span class="cl-meta">Isi input lalu'
            " submit untuk melihat estimasi.</span></div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="cl-card">'
            '<div class="cl-section-title">Kekuatan tekan beton berdasarkan usia perawatan</div>'
            '<p class="cl-note">Kurva akan muncul setelah input form diisi dan dilakukan prediksi</p>'
            '<p class="cl-note">Perhitungan merupakan estimasi.</p>'
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        predicted_mpa = output["predicted_mpa"]
        age = output["age"]
        target_mpa = output["target_mpa"]
        curve_values = output["curve_values"]
        out_of_range = output["out_of_range"]
        wb_ratio = output.get("wb_ratio")
        total_mass = output.get("total_mass")
        s28 = curve_values[AGES.index(28)]
        meets_target = s28 >= target_mpa
        badge_class = "cl-badge-ok" if meets_target else "cl-badge-bad"
        badge_label = "Memenuhi target" if meets_target else "Dibawah target"
        wb_text = f"{wb_ratio:.2f}" if wb_ratio is not None else "—"
        mass_text = f"{total_mass:,.1f} kg/m³" if total_mass is not None else "—"
        range_note = (
            f'<div class="cl-meta" style="margin-top:0.7rem;">Input diluar batas training: '
            f'{", ".join(out_of_range)}.</div>'
            if out_of_range
            else ""
        )

        st.markdown(
            f'<div class="cl-slab">'
            f'<div class="cl-big">{predicted_mpa:.2f}<small>MPa</small></div>'
            # f'<div class="cl-meta">Predicted at {age} days ({predicted_mpa:.2f} MPa exact model output)</div>'
            f'<span class="cl-badge {badge_class}">{badge_label} {target_mpa} MPa '
            f"({s28:.2f} MPa at 28 days)</span>"
            f'<div class="cl-mix-metrics">'
            f"<span>rasio air/binder : <strong>{wb_text}</strong></span>"
            f"<span>massa total campuran : <strong>{mass_text}</strong></span>"
            f"</div>"
            f"{range_note}"
            f"</div>",
            unsafe_allow_html=True,
        )

        with st.container(key="chart_card"):
            st.markdown('<div class="cl-section-title">Kekuatan tekan beton berdasarkan usia perawatan</div>', unsafe_allow_html=True)
            st.altair_chart(build_curing_chart(curve_values, target_mpa, age, predicted_mpa), use_container_width=True)
            st.markdown(
                '<p class="cl-note">Hasil prediksi bersifat estimasi,'
                " dan tidak menggantikan uji laboratorium.</p>",
                unsafe_allow_html=True,
            )

with st.expander("Bandingkan dua skenario"):
    base_payload = current_payload()
    with st.form("compare_form", enter_to_submit=False):
        comp_col_a, comp_col_b = st.columns(2)
        with comp_col_a:
            st.markdown("**Skenario A (baseline)**")
            a_cement = st.number_input("Semen A (kg/m³)", value=float(base_payload["Cement"]), step=1.0)
            a_water = st.number_input("Air A (kg/m³)", value=float(base_payload["Water"]), step=1.0)
            a_age = st.number_input("Umur pengujian A (hari)", value=int(base_payload["Age"]), step=1)
        with comp_col_b:
            st.markdown("**Skenario B (alternative)**")
            b_cement = st.number_input("Semen B (kg/m³)", value=float(base_payload["Cement"]) + 30.0, step=1.0)
            b_water = st.number_input("Air B (kg/m³)", value=float(base_payload["Water"]), step=1.0)
            b_age = st.number_input("Umur pengujian B (hari)", value=int(base_payload["Age"]), step=1)

        compare_submitted = st.form_submit_button("Bandingkan skenario", use_container_width=True)

    if compare_submitted:
        payload_a = {**base_payload, "Cement": a_cement, "Water": a_water, "Age": a_age}
        payload_b = {**base_payload, "Cement": b_cement, "Water": b_water, "Age": b_age}
        try:
            comp = compare_predictions(payload_a, payload_b)
            m1, m2, m3 = st.columns(3)
            m1.metric("Skenario A", f"{comp['prediction_a']:.2f} MPa")
            m2.metric("Skenario B", f"{comp['prediction_b']:.2f} MPa")
            m3.metric("Delta (B - A)", f"{comp['delta']:+.2f} MPa")
        except (ValueError, FileNotFoundError, RuntimeError) as err:
            st.error(str(err))