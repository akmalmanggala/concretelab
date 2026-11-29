# ConcreteLab — Model Card

**Model Version:** 1.0.0
**Owner:** P1 — ML Model Owner
**Model Status:** Verified Artifact, Integration Pending
**Last Verified:** 29 November 2026
**Related Tasks:** P1-01 to P1-06

---

## 1. Model Overview

ConcreteLab menggunakan model machine learning berbasis **Random Forest Regression** untuk memperkirakan kuat tekan beton (*concrete compressive strength*) berdasarkan komposisi material dan umur beton.

| Attribute | Description |
|---|---|
| Model | RandomForestRegressor |
| Task | Supervised Learning — Regression |
| Input Features | 8 original features |
| Prediction Target | Concrete Compressive Strength |
| Output Unit | Megapascal (MPa) |
| Scaling | Not required |
| Artifact Type | Serialized fitted scikit-learn estimator |
| Artifact Path | `ml/artifacts/concrete_pipeline.joblib` |
| Training Notebook | `ml/notebooks/implementation1_uts_full.ipynb` |

Artifact berisi estimator Random Forest yang telah dilatih, bukan keseluruhan objek `sklearn.pipeline.Pipeline`.

## 2. Dataset and Preprocessing

**Dataset:** Concrete Compressive Strength
**Source:** UCI Machine Learning Repository, Dataset ID 165
**Original Research:** Yeh (1998)

### Dataset Summary

| Description | Value |
|---|---:|
| Original records | 1,030 |
| Duplicate records removed | 25 |
| Final records | 1,005 |
| Training records | 804 |
| Test records | 201 |
| Train-test ratio | 80:20 |
| Random state | 42 |

Dataset diproses dengan menghapus baris duplikat sebelum pembagian data menggunakan `train_test_split()`.

### Input Feature Contract

Model membutuhkan delapan fitur dalam urutan berikut.

| Feature | Description | Unit |
|---|---|---|
| Cement | Kandungan semen | kg/m³ |
| Slag | Kandungan blast furnace slag | kg/m³ |
| FlyAsh | Kandungan fly ash | kg/m³ |
| Water | Kandungan air | kg/m³ |
| Superplasticizer | Kandungan superplasticizer | kg/m³ |
| CoarseAgg | Agregat kasar | kg/m³ |
| FineAgg | Agregat halus | kg/m³ |
| Age | Umur beton | Hari |

Target `Strength` tidak termasuk input pengguna.

Model deployment menggunakan delapan fitur asli tanpa feature engineering tambahan dan tanpa StandardScaler.

## 3. Model Selection — ADR-001

**Status:** ACCEPTED

### Candidates Evaluated

- DummyRegressor
- LinearRegression
- RandomForestRegressor
- MLPRegressor

### Test-Set Evaluation

| Model | R² | RMSE (MPa) | MAE (MPa) |
|---|---:|---:|---:|
| Dummy Regressor | -0.0028 | 17.2964 | 13.9719 |
| Linear Regression | 0.5802 | 11.1913 | 8.8953 |
| **Random Forest** | **0.9074** | **5.2552** | **3.4979** |
| MLP | 0.8352 | 7.0112 | 5.1899 |

### Training-Set Cross-Validation

Evaluasi tambahan menggunakan 3-fold cross-validation pada training set untuk membandingkan Random Forest dan MLP.

| Metric | Random Forest | MLP |
|---|---:|---:|
| Mean CV R² | 0.8803 | 0.8732 |
| Mean CV RMSE (MPa) | 5.4975 | 5.6776 |
| Mean CV MAE (MPa) | 4.0527 | 4.0537 |
| RMSE standard deviation | 0.2805 | 0.0856 |

### Final Decision

**RandomForestRegressor dengan delapan fitur asli dipilih sebagai model deployment ConcreteLab v1.0.**

Keputusan didasarkan pada performa evaluasi yang tersedia, kesederhanaan inference, konsistensi preprocessing, serta risiko integrasi dalam waktu pengembangan UAS.

Random Forest menunjukkan hasil test-set yang lebih baik pada eksperimen delapan fitur dan sedikit lebih unggul pada rata-rata CV RMSE.

**Trade-offs:**

- Selisih performa cross-validation antara Random Forest dan MLP relatif kecil.
- MLP menunjukkan convergence warning pada cross-validation, sehingga potensinya belum sepenuhnya dieksplorasi.
- Test set telah diperiksa selama proses perbandingan model. Karena itu, metrik test tidak boleh diklaim sebagai evaluasi final yang sepenuhnya independen dari proses pemilihan model.
- Eksperimen UTS dengan 13 fitur menghasilkan kesimpulan model yang berbeda. Eksperimen tersebut tidak digunakan untuk artifact deployment ini dan metriknya tidak dicampur dengan evaluasi delapan fitur.

Keputusan ini berlaku untuk model deployment ConcreteLab v1.0, bukan klaim bahwa Random Forest selalu lebih baik daripada Neural Network.

## 4. Model Serialization

**Status:** COMPLETED

Model terlatih disimpan menggunakan `joblib`.

**Artifact:** `ml/artifacts/concrete_pipeline.joblib`
**Artifact Size:** 1,655,324 bytes

### Training Environment

| Component | Version |
|---|---|
| Python | 3.13.18 |
| scikit-learn | 1.6.1 |
| joblib | 1.6.0 |

### Artifact Integrity

**SHA-256:**

`3f4049957179b7dffc4f7a68d92b5a8ad27b6bcd5ed2346eb857d5373dcca65e`

SHA-256 telah diverifikasi setelah artifact dipindahkan dari Google Colab ke repository dan dibandingkan dengan isi artifact pada Git commit.

## 5. Model Verification

**Status:** PASSED

### Golden Sample

| Feature | Value |
|---|---:|
| Cement | 152.7 |
| Slag | 144.7 |
| FlyAsh | 0.0 |
| Water | 178.1 |
| Superplasticizer | 8.0 |
| CoarseAgg | 999.7 |
| FineAgg | 822.2 |
| Age | 28 |

**Expected Model Prediction:** `21.007599999999993 MPa`

### Verification Results

| Test | Result |
|---|---|
| Model serialization | PASS |
| Colab deserialization | PASS |
| Before/after serialization parity | PASS |
| SHA-256 integrity | PASS |
| Fresh-process local inference | PASS |
| Application-level integration | PENDING |
| Deployment environment verification | PENDING |

Golden sample parity menggunakan toleransi absolut `1e-8 MPa`.

### Verified Local Environment

| Component | Version |
|---|---|
| Python | 3.13.11 |
| scikit-learn | 1.6.1 |
| joblib | 1.6.0 |

Artifact berhasil dimuat dan menghasilkan prediksi yang sama pada proses Python baru tanpa menjalankan training ulang.

Environment utama repository yang menggunakan scikit-learn 1.9.1 **belum diverifikasi** terhadap artifact ini. Integrasi harus menggunakan dependency yang kompatibel dan telah diuji.

## 6. Intended Use and Limitations

### Intended Use

Model digunakan untuk estimasi kuat tekan beton sebagai bagian dari demonstrasi akademik ConcreteLab.

### Limitations

- Prediksi merupakan estimasi statistik, bukan hasil pengujian laboratorium.
- Model dapat memberikan prediksi yang kurang akurat untuk komposisi beton atau umur yang berada di luar distribusi data training.
- Model tidak menggantikan uji kuat tekan, penilaian insinyur, atau sertifikasi keselamatan struktur konstruksi.
- Model belum divalidasi untuk penggunaan industri atau pengambilan keputusan keselamatan konstruksi.
- Metrik evaluasi yang dilaporkan memiliki keterbatasan karena test set telah digunakan dalam proses perbandingan kandidat model.

## 7. Engineering Handoff

**Status:** IN PROGRESS

Dokumentasi integrasi tersedia di:

`docs/ml_handoff.md`

### Integration Responsibilities

**P2 — Inference Engineer:** Mengimplementasikan inference service, urutan input, validasi, dan pengujian golden sample.

**P3 — Streamlit Developer:** Mengintegrasikan inference service dan menampilkan hasil dalam MPa beserta interpretasi serta disclaimer.

**P4 — QA & Deployment:** Memverifikasi integritas artifact, kompatibilitas environment, pengujian end-to-end, dan deployment.

### Handoff Acceptance Criteria

Handoff dianggap selesai apabila P2 berhasil melakukan inference menggunakan artifact yang disediakan, P3 menerima kontrak input-output, dan P4 memiliki informasi yang diperlukan untuk menguji deployment.

---

**Artifact Verification:** PASSED
**Integration Readiness:** Pending team integration testing