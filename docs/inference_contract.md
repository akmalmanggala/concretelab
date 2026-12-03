# Inference Contract — ConcreteLab

> **Owner:** Person 2 — Inference & Validation Engineer (Tasks `P2-01` s.d. `P2-07`)
> **Status:** Final & Terintegrasi dengan Artifact P1 (`v1.0`)
> **Model Artifact:** `ml/artifacts/concrete_pipeline.joblib` (`RandomForestRegressor`, 8 fitur asli, tanpa `StandardScaler`)
> **Environment Terverifikasi:** `Python 3.13`, `scikit-learn==1.6.1`, `joblib==1.6.0`

---

## 1. Public Interface (`src/prediction_service.py`)

```python
from src.prediction_service import (
    FEATURE_ORDER,
    validate_payload,
    predict_strength,
    compare_predictions,
)
```

### Fungsi Utama (P0 Wajib)
```python
predict_strength(payload: Mapping[str, Any]) -> float
```
- Memvalidasi seluruh 8 input, menyusun DataFrame 1 baris sesuai `FEATURE_ORDER`, memuat artifact model secara *cached* (tanpa retraining), dan mengembalikan estimasi kuat tekan beton dalam satuan **MPa** (`float`).

### Fungsi Perbandingan Skenario (P1 Opsional — Task `P2-07`)
```python
compare_predictions(payload_a: Mapping[str, Any], payload_b: Mapping[str, Any]) -> dict[str, float]
```
- Memanggil `predict_strength()` dua kali dengan model yang sama dan mengembalikan:
  `{"prediction_a": float, "prediction_b": float, "delta": prediction_b - prediction_a}`.

---

## 2. Input Contract (8 Fitur Tetap & Urutan Wajib)

| Urutan | Key Python | Label Pengguna | Tipe & Aturan Validasi | Satuan |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `Cement` | Semen | `int`/`float` finite, `>= 0` | kg/m³ |
| 2 | `Slag` | Blast furnace slag | `int`/`float` finite, `>= 0` (`0` valid) | kg/m³ |
| 3 | `FlyAsh` | Fly ash | `int`/`float` finite, `>= 0` (`0` valid) | kg/m³ |
| 4 | `Water` | Air | `int`/`float` finite, `>= 0` | kg/m³ |
| 5 | `Superplasticizer` | Superplasticizer | `int`/`float` finite, `>= 0` (`0` valid) | kg/m³ |
| 6 | `CoarseAgg` | Agregat kasar | `int`/`float` finite, `>= 0` | kg/m³ |
| 7 | `FineAgg` | Agregat halus | `int`/`float` finite, `>= 0` | kg/m³ |
| 8 | `Age` | Umur pengujian | `int` (bukan `bool`/`float`), `> 0` | hari |

> **Catatan:** Urutan key di dalam `dict` pemanggil boleh acak; service akan menormalkan urutan kolom DataFrame sesuai `FEATURE_ORDER` agar selalu sinkron dengan `model.feature_names_in_`.

---

## 3. Aturan Validasi & Penanganan Error

| Kondisi Input / Sistem | Exception | Perilaku yang Diharapkan di UI (P3) |
| :--- | :--- | :--- |
| `payload` bukan `dict`/`Mapping` | `ValueError` | Tampilkan pesan error ramah via `st.error(...)` |
| Ada key yang hilang (kurang dari 8) | `ValueError` | Sebutkan field yang kurang |
| Nilai bertipe `str`, `bool`, `None`, `NaN`, atau `Inf` | `ValueError` | Tolak input tanpa crash |
| Nilai salah satu dari 7 bahan `< 0` | `ValueError` | Jelaskan bahwa komposisi tidak boleh negatif |
| `Age <= 0` atau bukan bilangan bulat (`float`/`str`) | `ValueError` | Jelaskan bahwa umur harus bilangan bulat `> 0` |
| File `ml/artifacts/concrete_pipeline.joblib` hilang | `FileNotFoundError` | Tampilkan pesan ramah, **jangan** tampilkan raw traceback |
| Versi `scikit-learn`/`joblib` tidak kompatibel saat load | `RuntimeError` | Tampilkan pesan error env/artifact tanpa crash |

---

## 4. Golden Sample (Parity Test)

Sumber: `docs/ml_handoff.md` (P1)

```python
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
# Expected output: 21.007599999999993 MPa (toleransi absolut <= 1e-8 MPa)
```

---

## 5. Panduan Integrasi untuk P3 (`streamlit_app/app.py`)

Tambahkan root project ke `sys.path` di bagian atas `streamlit_app/app.py`, lalu panggil `predict_strength()` di dalam blok `try/except`:

```python
import sys
from pathlib import Path
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.prediction_service import predict_strength

try:
    result_mpa = predict_strength(payload)
    st.metric("Estimasi Kuat Tekan Beton", f"{result_mpa:.2f} MPa")
    st.caption("Hasil berupa estimasi model ML, bukan hasil uji laboratorium.")
except (ValueError, FileNotFoundError, RuntimeError) as err:
    st.error(str(err))
```
