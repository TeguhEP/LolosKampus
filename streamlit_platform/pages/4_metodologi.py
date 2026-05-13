# pages/4_metodologi.py
# Halaman Metodologi & Disclaimer

import os
import streamlit as st
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from utils import load_config, STATUS_CONFIG

st.set_page_config(
    page_title = "Metodologi — LolosKampus",
    page_icon  = "\u2139\ufe0f",
    layout     = "wide",
)

st.markdown("""
<style>
.main { background-color: #FAFAF8; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
.lk-card {
    background: white;
    border-radius: 12px;
    padding: 16px 20px;
    border: 1px solid #E8E8E4;
    margin-bottom: 12px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
</style>
""", unsafe_allow_html=True)

CFG = load_config()

st.markdown(
    "<h2 style='color:#0F6E56;margin-bottom:4px'>"
    "\u2139\ufe0f Metodologi & Cara Kerja</h2>"
    "<p style='color:#888;margin-bottom:20px'>"
    "Transparansi sistem rekomendasi LolosKampus"
    "</p>",
    unsafe_allow_html=True,
)

tab1, tab2, tab3, tab4 = st.tabs([
    "\U0001f4ca Cara Kerja",
    "\U0001f4c2 Sumber Data",
    "\u2699\ufe0f Variabel Scoring",
    "\u26a0\ufe0f Disclaimer",
])

# ══════════════════════════════════════════════════
# TAB 1 — CARA KERJA
# ══════════════════════════════════════════════════
with tab1:
    st.markdown("### \U0001f3af Cara Kerja Sistem")
    st.markdown(
        "LolosKampus menggunakan pendekatan "
        "**multi-variable probabilistic scoring** "
        "untuk memprediksi peluang masuk ke setiap "
        "program studi PTN."
    )

    st.markdown("#### \U0001f4d0 Formula Dasar")
    st.code(
        "Match Score = (pct_diterima / top_pct_siswa)\n"
        "              x trend_factor\n"
        "              x tier_factor\n"
        "              x choice_order_factor\n"
        "              x dt_trend_factor\n"
        "              x portfolio_factor\n"
        "              x school_akreditasi_factor\n"
        "\n"
        "# Jika ada data Schoolfess (n >= 3):\n"
        "Final Score = 0.60 x match_score\n"
        "            + 0.40 x schoolfess_signal",
        language="python",
    )

    st.markdown("#### \U0001f522 Score ke Probabilitas")
    st.code(
        "# Sigmoid function\n"
        "P = 1 / (1 + e^(-2 x (score - 1)))\n"
        "\n"
        "# Interpretasi:\n"
        "# Score >= 1.80 -> prob ~75%+ (SANGAT AMAN)\n"
        "# Score >= 1.30 -> prob ~60%+ (AMAN)\n"
        "# Score >= 0.70 -> prob ~35%+ (BERJUANG)\n"
        "# Score <  0.70 -> prob <35%  (GAMBLING)",
        language="python",
    )

    st.markdown("#### \U0001f4ca Klasifikasi Status")
    for status, cfg in STATUS_CONFIG.items():
        thresh_map = {
            "SANGAT AMAN": (
                "Score >= "
                + str(CFG["THRESHOLD_SANGAT_AMAN"])
                + " | Prob >= 75%"
            ),
            "AMAN": (
                "Score >= "
                + str(CFG["THRESHOLD_AMAN"])
                + " | Prob 60-75%"
            ),
            "BERJUANG": (
                "Score >= "
                + str(CFG["THRESHOLD_BERJUANG"])
                + " | Prob 35-60%"
            ),
            "GAMBLING": (
                "Score < "
                + str(CFG["THRESHOLD_BERJUANG"])
                + " | Prob < 35%"
            ),
        }
        thresh = thresh_map[status]
        color  = cfg["color"]
        bg     = cfg["bg"]
        emoji  = cfg["emoji"]
        st.markdown(
            "<div style='display:flex;"
            "align-items:center;gap:10px;"
            "margin-bottom:8px;padding:10px 12px;"
            "background:" + bg + ";"
            "border-radius:8px;"
            "border:1px solid " + color + "40'>"
            "<span style='font-size:1.3em'>"
            + emoji + "</span>"
            "<div>"
            "<div style='font-weight:700;"
            "color:" + color + "'>" + status + "</div>"
            "<div style='font-size:0.8em;color:#666'>"
            + thresh + "</div>"
            "</div></div>",
            unsafe_allow_html=True,
        )

    st.markdown("#### \U0001f3c6 Komposisi 10 Rekomendasi")
    st.markdown("Adaptif berdasarkan persentil nasional:")
    comp_data = [
        ("Top 5%",  "2","3","3","2"),
        ("Top 10%", "2","4","3","1"),
        ("Top 20%", "3","3","3","1"),
        ("Top 35%", "3","4","2","1"),
        ("Top 50%", "4","3","2","1"),
        ("> 50%",   "5","3","1","1"),
    ]
    header = (
        "| Persentil "
        "| Sangat Aman "
        "| Aman "
        "| Berjuang "
        "| Gambling |"
    )
    sep  = "|---|:---:|:---:|:---:|:---:|"
    rows = [header, sep]
    for r in comp_data:
        rows.append(
            "| " + r[0]
            + " | " + r[1]
            + " | " + r[2]
            + " | " + r[3]
            + " | " + r[4] + " |"
        )
    st.markdown("\n".join(rows))

# ══════════════════════════════════════════════════
# TAB 2 — SUMBER DATA
# ══════════════════════════════════════════════════
with tab2:
    st.markdown("### \U0001f4c2 Sumber Data")

    n_hadir   = CFG["UTBK_2026"]["n_hadir"]
    mean_2026 = CFG["MEAN_2026"]
    std_2026  = CFG["STD_2026"]

    sources = [
        {
            "name" : "SNPMB SNBT 2021-2026",
            "url"  : "https://snpmb.bppp.kemdikbud.go.id",
            "type" : "Resmi",
            "tc"   : "#0F6E56",
            "desc" : (
                "Data resmi daya tampung, peminat, "
                "dan rasio keketatan untuk 75 PTN "
                "dan 3.825 program studi."
            ),
            "stats": (
                "3.825 prodi | "
                "11.013 rows historis"
            ),
        },
        {
            "name" : "Schoolfess Community",
            "url"  : "https://schoolfess.id/skor-utbk",
            "type" : "Komunitas",
            "tc"   : "#185FA5",
            "desc" : (
                "Data crowdsourced nilai UTBK dan "
                "pilihan prodi dari komunitas "
                "Schoolfess (2022, 2023, 2025)."
            ),
            "stats": (
                "5.174 entri | "
                "Pearson r=0.979 | MAE=8.6 poin"
            ),
        },
        {
            "name" : "Distribusi UTBK 2023-2025",
            "url"  : "https://snpmb.bppp.kemdikbud.go.id",
            "type" : "Resmi",
            "tc"   : "#0F6E56",
            "desc" : (
                "Distribusi nasional nilai UTBK "
                "3 tahun terakhir untuk membangun "
                "model prediksi UTBK 2026."
            ),
            "stats": (
                "Prediksi 2026: mu="
                + str(mean_2026)
                + ", sigma=" + str(std_2026)
                + ", N~" + f"{n_hadir:,}"
            ),
        },
    ]

    for src in sources:
        tc = src["tc"]
        st.markdown(
            "<div class='lk-card'>"
            "<div style='display:flex;"
            "align-items:center;gap:10px;"
            "margin-bottom:10px'>"
            "<span style='background:" + tc + "20;"
            "color:" + tc + ";"
            "border:1px solid " + tc + ";"
            "border-radius:4px;"
            "padding:2px 8px;"
            "font-size:0.78em;"
            "font-weight:700'>"
            + src["type"] + "</span>"
            "<strong style='color:#222'>"
            + src["name"] + "</strong>"
            "</div>"
            "<p style='color:#555;font-size:0.9em;"
            "margin:0 0 8px;line-height:1.6'>"
            + src["desc"] + "</p>"
            "<div style='font-size:0.8em;color:#888'>"
            "\U0001f4ca " + src["stats"] + "</div>"
            "<a href='" + src["url"] + "' "
            "target='_blank' "
            "style='font-size:0.8em;color:#185FA5;"
            "display:block;margin-top:6px'>"
            "\U0001f517 " + src["url"] + "</a>"
            "</div>",
            unsafe_allow_html=True,
        )

    st.markdown("#### \U0001f4ca Coverage Passing Grade")
    cols = st.columns(3)
    cov_data = [
        ("67.8%", "Estimasi SNPMB",
         "Berbasis rasio historis", "#0F6E56"),
        ("27.7%", "Schoolfess Soft",
         "n=1-2 sampel", "#185FA5"),
        ("4.5%",  "Schoolfess Reliable",
         "n >= 3 sampel", "#BA7517"),
    ]
    for col, (val, label, sub, color) in zip(
        cols, cov_data
    ):
        with col:
            st.markdown(
                "<div class='lk-card' "
                "style='text-align:center;"
                "padding:16px'>"
                "<div style='font-size:1.6em;"
                "font-weight:700;"
                "color:" + color + "'>"
                + val + "</div>"
                "<div style='font-size:0.82em;"
                "color:#444;margin-top:4px'>"
                + label + "</div>"
                "<div style='font-size:0.75em;"
                "color:#aaa;margin-top:2px'>"
                + sub + "</div>"
                "</div>",
                unsafe_allow_html=True,
            )

# ══════════════════════════════════════════════════
# TAB 3 — VARIABEL SCORING
# ══════════════════════════════════════════════════
with tab3:
    st.markdown("### \u2699\ufe0f 11 Variabel Scoring")

    variables = [
        (1,  "Nilai UTBK",
         "Sangat Tinggi", "#0F6E56",
         "Nilai komposit atau per-subtes dikonversi "
         "ke persentil nasional menggunakan distribusi "
         "normal UTBK 2026 (mu=554, sigma=74.6)."),
        (2,  "Rasio Keketatan Historis",
         "Sangat Tinggi", "#0F6E56",
         "Rata-rata rasio peminat/DT selama 5 tahun "
         "(2021-2025). Mencerminkan tingkat kompetisi "
         "sesungguhnya."),
        (3,  "Tren Peminat",
         "Sedang", "#BA7517",
         "Rising=x0.90, Stable=x1.00, "
         "Falling=x1.10."),
        (4,  "Tier PTN",
         "Sedang", "#BA7517",
         "Tier 1=x0.88, Tier 2=x1.00, "
         "Tier 3=x1.10."),
        (5,  "Bobot Subtes per Prodi",
         "Tinggi", "#1D9E75",
         "10 cluster program studi dengan bobot "
         "subtes berbeda. Saintek: Matematika dominan. "
         "Soshum: Penalaran Umum dominan."),
        (6,  "Urutan Pilihan",
         "Rendah", "#888780",
         "P1=x1.08, P2=x1.00, P3=x0.96, P4=x0.92."),
        (7,  "Kuota SNBT",
         "Rendah", "#888780",
         "~75% dari total DT tersedia untuk SNBT."),
        (8,  "Tren Daya Tampung",
         "Rendah", "#888780",
         "DT naik >15%=x1.08, turun >15%=x0.93."),
        (9,  "Nilai Minimum Subtes",
         "Tinggi (jika berlaku)", "#BA7517",
         "Jika di bawah threshold, "
         "score dikurangi proporsional."),
        (10, "Kualitas Portofolio",
         "Sangat Tinggi (jika perlu)", "#185FA5",
         "Excellent=x1.25, Good=x1.12, "
         "Average=x1.00, Poor=x0.75."),
        (11, "Akreditasi Sekolah",
         "Rendah", "#888780",
         "A=x1.05, B=x1.02, C=x0.99, "
         "Belum=x0.97."),
    ]

    impact_colors = {
        "Sangat Tinggi"              : "#0F6E56",
        "Tinggi"                     : "#1D9E75",
        "Tinggi (jika berlaku)"      : "#BA7517",
        "Sangat Tinggi (jika perlu)" : "#185FA5",
        "Sedang"                     : "#BA7517",
        "Rendah"                     : "#888780",
    }

    for no, name, impact, color, desc in variables:
        ic = impact_colors.get(impact, "#888")
        st.markdown(
            "<div class='lk-card' "
            "style='padding:12px 18px;"
            "border-left:3px solid " + color + "'>"
            "<div style='display:flex;"
            "align-items:flex-start;gap:12px'>"
            "<div style='width:30px;height:30px;"
            "border-radius:50%;"
            "background:" + color + "20;"
            "color:" + color + ";"
            "font-weight:700;font-size:0.9em;"
            "display:flex;align-items:center;"
            "justify-content:center;"
            "flex-shrink:0'>"
            + str(no) + "</div>"
            "<div style='flex:1'>"
            "<div style='font-weight:700;"
            "color:#222;margin-bottom:3px'>"
            + name
            + "<span style='background:" + ic + "20;"
            "color:" + ic + ";"
            "border-radius:4px;"
            "padding:1px 7px;font-size:0.72em;"
            "font-weight:600;margin-left:8px'>"
            + impact + "</span></div>"
            "<div style='font-size:0.87em;"
            "color:#555;line-height:1.55'>"
            + desc + "</div>"
            "</div></div></div>",
            unsafe_allow_html=True,
        )

# ══════════════════════════════════════════════════
# TAB 4 — DISCLAIMER
# ══════════════════════════════════════════════════
with tab4:
    st.markdown("### \u26a0\ufe0f Disclaimer Penting")

    st.error(
        "**LolosKampus BUKAN tool resmi dari "
        "SNPMB / Kemdikbud / PTN manapun.** "
        "Platform ini adalah tools bantu prediksi "
        "berbasis data historis dan model statistik. "
        "Hasil rekomendasi tidak menjamin kelulusan."
    )

    disclaimers = [
        ("\U0001f4ca", "Data Tidak Resmi",
         "Passing grade dan probabilitas adalah "
         "estimasi berdasarkan data historis SNPMB "
         "dan komunitas Schoolfess. Bukan angka "
         "resmi dari PTN atau SNPMB."),
        ("\U0001f4cb", "Perubahan Kebijakan",
         "SNPMB dapat mengubah aturan, daya tampung, "
         "atau sistem seleksi setiap tahun. "
         "Selalu cek snpmb.bppp.kemdikbud.go.id."),
        ("\U0001f3b2", "Faktor Tak Terukur",
         "Banyak faktor yang tidak bisa dimodelkan: "
         "kebijakan afirmasi, kuota daerah, dan "
         "faktor lain yang tidak dipublikasikan PTN."),
        ("\u2696\ufe0f", "Bobot Subtes Tidak Resmi",
         "SNPMB tidak mempublikasikan bobot subtes "
         "resmi per prodi. Bobot berdasarkan analisis "
         "data komunitas dan pola historis."),
        ("\U0001f4a1", "Gunakan Sebagai Referensi",
         "Gunakan LolosKampus sebagai salah satu "
         "referensi. Konsultasikan juga dengan "
         "guru BK atau konselor pendidikan."),
        ("\U0001f4c8", "Coverage Data",
         "Coverage Schoolfess hanya 32.2% dari total "
         "prodi. Sisanya adalah estimasi murni "
         "berbasis rasio historis SNPMB."),
    ]

    for icon, title, text in disclaimers:
        st.markdown(
            "<div class='lk-card' "
            "style='padding:14px 18px'>"
            "<div style='font-weight:700;"
            "color:#444;margin-bottom:6px'>"
            + icon + " " + title + "</div>"
            "<div style='font-size:0.9em;"
            "color:#555;line-height:1.6'>"
            + text + "</div>"
            "</div>",
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown("### \U0001f4ec Tentang Platform")
    st.markdown(
        "Platform ini dibuat untuk tujuan edukasi "
        "dan membantu siswa Indonesia merencanakan "
        "perjalanan akademik mereka."
    )
    st.markdown(
        "**Tech stack:** Python, Streamlit, "
        "Pandas, Scipy, Plotly, Folium"
    )

    mean_val = CFG["MEAN_2026"]
    std_val  = CFG["STD_2026"]
    n_val    = CFG["UTBK_2026"]["n_hadir"]

    st.markdown(
        "<div style='background:#F0FAF5;"
        "border-radius:8px;padding:12px 16px;"
        "border:1px solid #0F6E5640;"
        "margin-top:12px'>"
        "<div style='font-size:0.85em;"
        "color:#0F6E56;font-weight:600'>"
        "\U0001f4c5 Data terakhir diperbarui:</div>"
        "<div style='font-size:0.82em;"
        "color:#555;margin-top:4px'>"
        "SNPMB: UTBK SNBT 2025 (prediksi 2026)<br>"
        "Schoolfess: 2022, 2023, 2025<br>"
        "UTBK 2026: mu=" + str(mean_val)
        + ", sigma=" + str(std_val)
        + ", N~" + f"{n_val:,}"
        + "</div></div>",
        unsafe_allow_html=True,
    )
