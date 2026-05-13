# 🎯 LolosKampus

**Platform Rekomendasi PTN untuk SNBT 2026**

LolosKampus adalah platform data science yang membantu siswa Indonesia merencanakan pilihan PTN secara strategis berdasarkan nilai UTBK mereka.

---

## ✨ Fitur Utama

| Fitur | Deskripsi |
|---|---|
| 🏆 **Rekomendasi Terbaik** | 10-30 rekomendasi prodi PTN dipersonalisasi berdasarkan nilai UTBK, domain, wilayah, dan tier PTN |
| 📋 **Strategi 4 Pilihan SNBT** | Susunan pilihan optimal sesuai aturan SNBT 2026 (maks 2 akademik + min 1 vokasi) |
| 🔍 **Preview Passing Grade** | Estimasi nilai minimum masuk 3.825 program studi di 75 PTN |
| 🗺️ **Peta Sebaran PTN** | Visualisasi interaktif lokasi dan profil 75 PTN Indonesia |
| ℹ️ **Metodologi Transparan** | Penjelasan lengkap sistem scoring dan sumber data |

---

## 📊 Data & Metodologi

- **Sumber Data:**
  - SNPMB SNBT 2021–2026 (data resmi daya tampung & peminat)
  - Schoolfess Community 2022–2025 (data crowdsourced nilai UTBK)
- **Coverage:** 3.825 prodi × 75 PTN seluruh Indonesia
- **Distribusi UTBK 2026:** μ=554.03, σ=74.6, N≈909.654 peserta

### Model Probabilitas

Platform menggunakan **Two-Signal Probabilistic Scoring**:

    prob = 0.50 x signal_rasio + 0.50 x signal_pg

    Signal 1 — Rasio Keketatan (50%):
      pct_diterima = (1 / rasio) x 100
      sig_rasio = sigmoid(-0.8 x gap_normalized)

    Signal 2 — PG vs Nilai (50%):
      pg_gap = nilai_siswa - pg_estimasi
      sig_pg = sigmoid(0.055 x pg_gap)

### Klasifikasi Status Peluang

| Status | Probabilitas | Arti |
|---|---|---|
| 🟢 **SANGAT AMAN** | ≥ 75% | Nilai jauh di atas PG |
| ✅ **AMAN** | 60–75% | Nilai di atas PG |
| ⚡ **BERJUANG** | 35–60% | Nilai mendekati PG |
| 🎲 **GAMBLING** | < 35% | Nilai di bawah PG |

### Tier PTN

| Tier | Label | Contoh | Max Prob |
|---|---|---|---|
| 1 | Elite | UI, ITB, UGM, IPB, ITS | 72% |
| 2 | Regional | UNDIP, UNAIR, UNS, UNPAD | 80% |
| 3 | Lokal | PTN daerah | 82% |

---

## 🛠️ Tech Stack

- Python 3.13
- Streamlit — Web framework
- Pandas + NumPy — Data processing
- SciPy — Statistical modeling
- Plotly — Interactive charts
- Folium — Interactive maps
- Parquet + JSON — Data storage

---

## 📁 Struktur Project

    LolosKampus/
    ├── data/
    │   ├── app/               # Pre-computed lookup tables
    │   └── processed/         # Cleaned datasets
    ├── notebooks/             # Jupyter notebooks
    ├── streamlit_platform/    # Main recommendation platform
    │   ├── app.py             # Entry point & sidebar
    │   ├── utils.py           # Scoring engine
    │   └── pages/
    │       ├── 1_rekomendasi.py
    │       ├── 2_passing_grade.py
    │       ├── 3_peta_ptn.py
    │       └── 4_metodologi.py
    ├── reports/               # EDA visualizations
    └── requirements.txt

---

## 🚀 Cara Menjalankan

    # Clone repository
    git clone https://github.com/TeguhEP/LolosKampus.git
    cd LolosKampus

    # Install dependencies
    pip install -r requirements.txt

    # Run platform
    streamlit run streamlit_platform/app.py

---

## ⚠️ Disclaimer

> Platform ini adalah tools bantu prediksi berbasis data historis dan model statistik.
> **BUKAN tool resmi SNPMB / Kemdikbud / PTN manapun.**
> Hasil rekomendasi tidak menjamin kelulusan.
> Selalu verifikasi informasi terbaru di https://snpmb.bppp.kemdikbud.go.id

---

## 📬 Author

**Praharadata** | Data Science Project 2025–2026

[![GitHub](https://img.shields.io/badge/GitHub-TeguhEP-black?logo=github)](https://github.com/TeguhEP)
