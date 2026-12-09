# QA Report & Acceptance Matrix — ConcreteLab (Streamlit & Flask)

> **Cakupan:** Layanan Inferensi (`src/prediction_service.py`), Aplikasi Streamlit (`streamlit_app/app.py`), dan Aplikasi Flask (`flask_app/app.py`)
> **Tanggal Verifikasi:** 9 Desember 2026

---

## 1. Golden Sample Reference

- **Payload:**
  ```json
  {
    "Cement": 152.7,
    "Slag": 144.7,
    "FlyAsh": 0.0,
    "Water": 178.1,
    "Superplasticizer": 8.0,
    "CoarseAgg": 999.7,
    "FineAgg": 822.2,
    "Age": 28
  }
  ```
- **Expected Output (`predict_strength`):** `21.0076` MPa (ditampilkan pada UI sebagai **`21.01 MPa`**)

---

## 2. Ringkasan Pengujian Otomatis (`pytest`)

Perintah eksekusi dari root `concretelab/`:
```bash
./venv/bin/pytest -v tests
```

| Suite Pengujian | Berkas | Jumlah Test | Hasil |
| :--- | :--- | :---: | :---: |
| Inference & Validation Service | `tests/test_prediction_service.py` | 36 | **36 PASSED** |
| Streamlit UI (`AppTest`) | `tests/test_streamlit_app.py` | 5 | **5 PASSED** |
| Flask Web & JSON API | `tests/test_flask_app.py` | 6 | **6 PASSED** |
| **Total** | | **47** | **47 PASSED** (7.73s) |

---

## 3. Acceptance Test Matrix (TC01–TC12)

Mengacu pada template `tests/test_acceptance.md`:

| ID | Test Case | Expected Result | Status | Catatan Verifikasi |
| :---: | :--- | :--- | :---: | :--- |
| TC01 | Semua 8 input valid | Result float MPa dan bukan nilai mock | [x] | Lulus di `test_tc01_and_golden_sample_parity`, `test_streamlit_load_golden_sample_and_submit`, & `test_predict_post_valid_renders_result_and_chart` (`21.0076 MPa`) |
| TC02 | Input sama ke service, Streamlit, dan Flask | Prediksi sama sesuai pembulatan yang ditampilkan | [x] | Streamlit & Flask sama-sama memanggil `predict_strength()` dari `src/prediction_service.py` |
| TC03 | Missing input / field tidak valid | Pesan validasi jelas, tidak crash | [x] | Lulus di `test_tc03_missing_field_raises_value_error` & `test_tc03_non_mapping_payload_raises_value_error` |
| TC04 | String / `NaN` / `Inf` pada service | Ditolak dengan controlled error | [x] | Lulus di `test_tc04_non_numeric_or_non_finite_material_raises_value_error` |
| TC05 | Nilai bahan negatif | Ditolak dengan penjelasan | [x] | Lulus di `test_tc05_negative_material_raises_value_error` untuk seluruh 7 fitur material |
| TC06 | `Age <= 0` atau non-integer | Ditolak / dibatasi dengan jelas | [x] | Lulus di `test_tc06_invalid_age_raises_value_error`, `test_streamlit_invalid_age_shows_error`, & `test_predict_post_invalid_age_returns_400` |
| TC07 | `Slag` / `FlyAsh` / `Superplasticizer` = 0 | Tetap diterima bila input lain valid | [x] | Lulus di `test_tc07_zero_optional_admixtures_accepted` |
| TC08 | Reset form | Kembali ke nilai contoh/default | [x] | Lulus di `test_streamlit_reset_restores_defaults` (Streamlit) & `test_predict_post_golden_and_reset` (Flask) |
| TC09 | Model artifact hilang | App menampilkan error terbaca, tidak raw traceback | [x] | Lulus di `test_tc09_missing_artifact_raises_file_not_found`; UI menangkap `FileNotFoundError` |
| TC10 | Fresh clone / restart | Run sesuai `README.md`, tanpa retraining | [ ] | *Checklist manual saat demo*: jalankan `pip install -r requirements.txt` lalu jalankan app |
| TC11 | Demo tanpa internet | Fallback lokal dapat dijalankan | [x] | Model `.joblib` lokal; grafik SVG pada Flask berjalan tanpa CDN eksternal |
| TC12 | Pernyataan batasan | Aplikasi tidak menjanjikan kelayakan konstruksi | [x] | Disclaimer tercantum pada UI Streamlit, UI Flask, dan `README.md` |

---

## 4. Matriks QA Khusus Aplikasi Streamlit (`tests/test_streamlit_app.py`)

| ID | Skenario Uji | Metode (`AppTest`) | Expected Result | Status |
| :---: | :--- | :--- | :--- | :---: |
| ST01 | Render awal halaman | `test_streamlit_initial_render` | Tidak ada exception; `mix_Cement == 300.0`, `mix_Age == 28`, `target_mpa == 30` | [x] |
| ST02 | Load golden sample & Submit | `test_streamlit_load_golden_sample_and_submit` | Muncul toast, `prediction_output` terisi `21.01` MPa dan tampil di markdown | [x] |
| ST03 | Validasi input tidak valid | `test_streamlit_invalid_age_shows_error` | `Age = 0` menghasilkan 1 `st.error` berisi `"Age"` tanpa crash | [x] |
| ST04 | Reset form | `test_streamlit_reset_restores_defaults` | Input kembali ke default (`300.0`, `28`) dan `prediction_output` kembali `None` | [x] |
| ST05 | Bandingkan dua skenario | `test_streamlit_compare_scenarios` | Tampil 3 `st.metric` (`Skenario A`, `Skenario B`, `Delta (B - A)`) | [x] |

---

## 5. Matriks QA Khusus Aplikasi Flask (`tests/test_flask_app.py`)

| ID | Skenario Uji | Endpoint / Metode | Expected Result | Status |
| :---: | :--- | :--- | :--- | :---: |
| FL01 | Halaman awal & form 8 fitur | `GET /` | HTTP `200`, tampil form *Mix design* dan panel *Bandingkan dua skenario* | [x] |
| FL02 | Prediksi valid & grafik kurva | `POST /predict` (`action=submit`) | HTTP `200`, tampil nilai MPa, rasio air/binder, massa total, dan `<svg id="curing-chart">` | [x] |
| FL03 | Muat golden sample & reset | `POST /predict` (`action=golden` / `reset`) | HTTP `200`, notifikasi *Golden sample values loaded.* dan kembali ke state awal saat reset | [x] |
| FL04 | Validasi input tidak valid | `POST /predict` (`Age=0`) | HTTP `400`, tampil pesan error validasi `Age` tanpa crash | [x] |
| FL05 | Perbandingan dua skenario | `POST /compare` | HTTP `200`, tampil `Skenario A`, `Skenario B`, dan `Delta (B - A)` | [x] |
| FL06 | RESTful JSON API | `POST /api/predict` & `POST /api/compare` | HTTP `200`, JSON berisi `predicted_mpa` (float), 7 titik `chart_points`, dan `delta` | [x] |

---

## 6. Panduan Eksekusi Manual (Pre-Demo Check)

1. **Jalankan seluruh automated test:**
   ```bash
   ./venv/bin/pytest -v tests
   ```
2. **Jalankan versi Streamlit (untuk demo utama):**
   ```bash
   ./venv/bin/streamlit run streamlit_app/app.py
   ```
3. **Jalankan versi Flask (jika menguji/mendemokan versi Flask):**
   ```bash
   ./venv/bin/python flask_app/app.py
   ```
