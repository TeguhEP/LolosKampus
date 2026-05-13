# LolosKampus Platform — app.py
# Main entry point

import os
import streamlit as st
from pathlib import Path
import sys

# Add parent to path for utils import
sys.path.insert(0, str(Path(__file__).parent))
from utils import (
    load_config, load_ptn_list,
    nilai_to_percentile,
    STATUS_CONFIG, SUBTES_LABELS, SUBTES_KEYS,
    SCHOOL_OPTIONS, PORTFOLIO_OPTIONS,
    JENJANG_OPTIONS, WILAYAH_OPTIONS, TIER_OPTIONS,
    needs_portfolio,
)

CFG = load_config()

# ══════════════════════════════════════════════════
# PAGE CONFIG
# ══════════════════════════════════════════════════
st.set_page_config(
    page_title = "LolosKampus — Rekomendasi PTN 2026",
    page_icon  = "🎯",
    layout     = "wide",
    initial_sidebar_state = "expanded",
)

# ══════════════════════════════════════════════════
# CUSTOM CSS
# ══════════════════════════════════════════════════
st.markdown("""
<style>
/* Main font & background */
.main { background-color: #FAFAF8; }

/* Hide default streamlit header */
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }

/* Card style */
.lk-card {
    background    : white;
    border-radius : 12px;
    padding       : 20px 24px;
    border        : 1px solid #E8E8E4;
    margin-bottom : 16px;
    box-shadow    : 0 1px 3px rgba(0,0,0,0.06);
}

/* Status badge */
.badge-sa {
    background:#E8F5F1; color:#0F6E56;
    border:1px solid #0F6E56;
    border-radius:6px; padding:3px 10px;
    font-weight:700; font-size:0.85em;
}
.badge-a {
    background:#F0FAF5; color:#1D9E75;
    border:1px solid #1D9E75;
    border-radius:6px; padding:3px 10px;
    font-weight:700; font-size:0.85em;
}
.badge-b {
    background:#FEF9EC; color:#BA7517;
    border:1px solid #BA7517;
    border-radius:6px; padding:3px 10px;
    font-weight:700; font-size:0.85em;
}
.badge-g {
    background:#FEF0EB; color:#D85A30;
    border:1px solid #D85A30;
    border-radius:6px; padding:3px 10px;
    font-weight:700; font-size:0.85em;
}

/* Sidebar */
.css-1d391kg { background-color: #F5F5F0; }

/* Metric */
.lk-metric {
    text-align: center;
    padding: 12px;
    background: white;
    border-radius: 8px;
    border: 1px solid #E8E8E4;
}
.lk-metric-value {
    font-size: 1.8em;
    font-weight: 700;
    color: #0F6E56;
}
.lk-metric-label {
    font-size: 0.8em;
    color: #888780;
    margin-top: 2px;
}

/* Rank number */
.rank-num {
    width: 28px; height: 28px;
    border-radius: 50%;
    background: #E8F5F1;
    color: #0F6E56;
    font-weight: 700;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.9em;
}

/* Progress bar custom */
.prob-bar-wrap {
    background: #F0F0EC;
    border-radius: 4px;
    height: 8px;
    overflow: hidden;
}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════
def init_session():
    defaults = {
        "nilai_utbk"      : 600.0,
        "input_mode"      : "Nilai Komposit",
        "subtes_scores"   : {},
        "gender"          : "Laki-laki",
        "school_akreditasi": "B / Baik Sekali",
        "portfolio_quality": "none",
        "choice_order"    : 1,
        "filter_jenjang"  : ["Semua"],
        "filter_domain"   : "semua",
        "filter_wilayah"  : ["Semua"],
        "filter_tier"     : [1, 2, 3],
        "hasil_ready"     : False,
        "last_query"      : {},
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_session()

# ══════════════════════════════════════════════════
# SIDEBAR — Input Nilai (permanent)
# ══════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding:8px 0 16px">
        <span style="font-size:2em">🎯</span><br>
        <span style="font-size:1.3em; font-weight:700;
        color:#0F6E56">LolosKampus</span><br>
        <span style="font-size:0.8em; color:#888">
        Rekomendasi PTN SNBT 2026</span>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── Input mode ────────────────────────────────
    st.markdown("#### 📝 Masukkan Nilai UTBK")
    input_mode = st.radio(
        "Mode input:",
        ["Nilai Komposit", "Nilai Per Subtes"],
        index=0 if st.session_state[
            "input_mode"
        ] == "Nilai Komposit" else 1,
        horizontal=True,
        label_visibility="collapsed",
    )
    st.session_state["input_mode"] = input_mode

    if input_mode == "Nilai Komposit":
        nilai = st.number_input(
            "Nilai UTBK (Try Out)",
            min_value=400.0,
            max_value=820.0,
            value=float(
                st.session_state["nilai_utbk"]
            ),
            step=1.0,
            format="%.1f",
        )
        st.session_state["nilai_utbk"]    = nilai
        st.session_state["subtes_scores"] = {}

    else:
        st.markdown(
            "<small>Masukkan nilai per subtes:</small>",
            unsafe_allow_html=True
        )
        subtes = {}
        # TPS section
        with st.expander("📚 TPS", expanded=True):
            subtes["penalaran_umum"] = st.slider(
                "Penalaran Umum",
                300, 900,
                st.session_state["subtes_scores"]
                .get("penalaran_umum", 500),
                5,
            )
            subtes["pengetahuan_umum"] = st.slider(
                "Pengetahuan & Pemahaman Umum",
                300, 900,
                st.session_state["subtes_scores"]
                .get("pengetahuan_umum", 500),
                5,
            )
            subtes["bacaan_menulis"] = st.slider(
                "Pemahaman Bacaan & Menulis",
                300, 900,
                st.session_state["subtes_scores"]
                .get("bacaan_menulis", 500),
                5,
            )
            subtes["kuantitatif"] = st.slider(
                "Pengetahuan Kuantitatif",
                300, 900,
                st.session_state["subtes_scores"]
                .get("kuantitatif", 500),
                5,
            )
        # Literasi section
        with st.expander("📖 Literasi", expanded=True):
            subtes["literasi_indo"] = st.slider(
                "Literasi Bahasa Indonesia",
                300, 900,
                st.session_state["subtes_scores"]
                .get("literasi_indo", 500),
                5,
            )
            subtes["literasi_inggris"] = st.slider(
                "Literasi Bahasa Inggris",
                300, 900,
                st.session_state["subtes_scores"]
                .get("literasi_inggris", 500),
                5,
            )
            subtes["penalaran_mat"] = st.slider(
                "Penalaran Matematika",
                300, 900,
                st.session_state["subtes_scores"]
                .get("penalaran_mat", 500),
                5,
            )

        # Compute composite
        std_w    = {
            "penalaran_umum"  : 0.175,
            "pengetahuan_umum": 0.125,
            "bacaan_menulis"  : 0.150,
            "kuantitatif"     : 0.150,
            "literasi_indo"   : 0.150,
            "literasi_inggris": 0.100,
            "penalaran_mat"   : 0.150,
        }
        komposit = sum(
            subtes[k] * v
            for k, v in std_w.items()
        )
        st.info(
            f"📊 Nilai Komposit: **{komposit:.1f}**"
        )
        st.session_state["nilai_utbk"]    = komposit
        st.session_state["subtes_scores"] = subtes

    # ── Percentile display ────────────────────────
    pct = nilai_to_percentile(
        st.session_state["nilai_utbk"]
    )
    lulus_color = "#0F6E56" if pct["lulus"]                   else "#D85A30"
    lulus_text  = "✅ Di atas threshold lulus"                   if pct["lulus"]                   else "❌ Di bawah threshold lulus"
    st.markdown(f"""
    <div style="background:#F0FAF5; border-radius:8px;
    padding:10px 14px; margin-top:8px;
    border-left:3px solid #0F6E56">
        <div style="font-size:1.2em; font-weight:700;
        color:#0F6E56">
            Top {pct["top_pct"]:.1f}% Nasional
        </div>
        <div style="font-size:0.85em; color:#444">
            {pct["kategori"]}
        </div>
        <div style="font-size:0.75em;
        color:{lulus_color}; margin-top:4px">
            {lulus_text}
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── Profil siswa ──────────────────────────────
    st.markdown("#### 👤 Profil Siswa")

    gender = st.selectbox(
        "Jenis Kelamin",
        ["Laki-laki", "Perempuan"],
        index=0 if st.session_state[
            "gender"
        ] == "Laki-laki" else 1,
    )
    st.session_state["gender"] = gender

    school = st.selectbox(
        "Akreditasi Sekolah",
        SCHOOL_OPTIONS,
        index=SCHOOL_OPTIONS.index(
            st.session_state["school_akreditasi"]
        ) if st.session_state[
            "school_akreditasi"
        ] in SCHOOL_OPTIONS else 1,
    )
    st.session_state["school_akreditasi"] = school

    st.divider()

    # ── Filter preferensi ─────────────────────────
    st.markdown("#### 🔍 Filter Preferensi")

    jenjang_sel = st.multiselect(
        "Jenjang",
        JENJANG_OPTIONS,
        default=["Semua"],
    )
    st.session_state["filter_jenjang"] = (
        jenjang_sel if jenjang_sel else ["Semua"]
    )

    wilayah_sel = st.multiselect(
        "Wilayah PTN",
        WILAYAH_OPTIONS,
        default=["Semua"],
    )
    st.session_state["filter_wilayah"] = (
        wilayah_sel if wilayah_sel else ["Semua"]
    )

    tier_sel = st.selectbox(
        "Tier PTN",
        list(TIER_OPTIONS.keys()),
        index=0,
    )
    st.session_state["filter_tier"] = (
        TIER_OPTIONS[tier_sel]
    )

    domain_sel = st.selectbox(
        "Domain/Jurusan SMA",
        ["Semua", "Saintek", "Soshum"],
        index=0,
        help=(
            "Saintek: Teknik, Kedokteran, "
            "Sains, Pertanian. "
            "Soshum: Hukum, Ekonomi, "
            "Sosial, Humaniora."
        ),
    )
    st.session_state["filter_domain"] = (
        domain_sel.lower()
        if domain_sel != "Semua"
        else "semua"
    )

    st.divider()

    # ── Search button ─────────────────────────────
    if st.button(
        "🔍 Cari Rekomendasi",
        type="primary",
        use_container_width=True,
    ):
        st.session_state["hasil_ready"] = True
        st.session_state["last_query"]  = {
            "nilai_utbk"      : st.session_state[
                "nilai_utbk"],
            "subtes_scores"   : st.session_state[
                "subtes_scores"],
            "gender"          : gender.lower(),
            "school_akreditasi": school,
            "filter_jenjang"  : st.session_state[
                "filter_jenjang"],
            "filter_wilayah"  : st.session_state[
                "filter_wilayah"],
            "filter_tier"     : st.session_state[
                "filter_tier"],
            "filter_domain"   : st.session_state[
                "filter_domain"],
        }

# ══════════════════════════════════════════════════
# MAIN CONTENT — Home Page
# ══════════════════════════════════════════════════
st.markdown("""
<div style="padding: 8px 0 24px">
    <h1 style="margin:0; color:#0F6E56;
    font-size:2em">
        🎯 LolosKampus
    </h1>
    <p style="color:#888; margin:4px 0 0;
    font-size:1.05em">
        Platform Rekomendasi PTN SNBT 2026 —
        Temukan kampus terbaik sesuai nilai Try Out-mu
    </p>
</div>
""", unsafe_allow_html=True)

if not st.session_state["hasil_ready"]:
    # ── Landing page ──────────────────────────────
    col1, col2, col3, col4 = st.columns(4)
    metrics = [
        ("75", "PTN Tersedia",        "🏛️"),
        ("3.825", "Program Studi",    "📚"),
        ("957", "Prodi Unik",         "🔬"),
        ("11", "Variabel Scoring",    "⚙️"),
    ]
    for col, (val, label, icon) in zip(
        [col1,col2,col3,col4], metrics
    ):
        with col:
            st.markdown(f"""
            <div class="lk-card" style="
            text-align:center">
                <div style="font-size:1.8em">
                    {icon}
                </div>
                <div style="font-size:1.6em;
                font-weight:700; color:#0F6E56">
                    {val}
                </div>
                <div style="font-size:0.85em;
                color:#888">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    col_l, col_r = st.columns([1, 1])
    with col_l:
        st.markdown("""
        ### 🚀 Cara Menggunakan Platform

        **1. Input Nilai UTBK** _(sidebar kiri)_
        Masukkan nilai Try Out dalam bentuk
        komposit atau per subtes untuk hasil
        yang lebih akurat.

        **2. Lengkapi Profil**
        Isi jenis kelamin dan akreditasi sekolah
        untuk rekomendasi yang lebih personal.

        **3. Pilih Filter** _(opsional)_
        Filter berdasarkan jenjang, wilayah,
        atau tier PTN sesuai preferensi.

        **4. Klik "Cari Rekomendasi"**
        Sistem akan menampilkan 10 rekomendasi
        terbaik + strategi 4 pilihan SNBT.
        """)

    with col_r:
        st.markdown("### 📊 Sistem Klasifikasi")
        for status, cfg in STATUS_CONFIG.items():
            st.markdown(f"""
            <div class="lk-card" style="
            border-left:4px solid {cfg["color"]};
            margin-bottom:8px; padding:12px 16px">
                <span style="font-size:1.2em">
                    {cfg["emoji"]}
                </span>
                <strong style="color:{cfg["color"]}">
                    {status}
                </strong>
                <span style="color:#666;
                font-size:0.9em"> — {cfg["desc"]}
                </span>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    ### 🗺️ Navigasi Platform

    Gunakan menu di sidebar kiri untuk mengakses:
    """)

    col1, col2, col3, col4 = st.columns(4)
    pages = [
        ("🎯","Rekomendasi",
         "10 rekomendasi + strategi 4 pilihan SNBT",
         "pages/1_rekomendasi.py"),
        ("🔍","Passing Grade",
         "Preview estimasi PG per PTN atau Prodi",
         "pages/2_passing_grade.py"),
        ("🗺️","Peta PTN",
         "Visualisasi sebaran PTN di Indonesia",
         "pages/3_peta_ptn.py"),
        ("ℹ️","Metodologi",
         "Cara kerja sistem & disclaimer",
         "pages/4_metodologi.py"),
    ]
    for col, (icon, title, desc, _) in zip(
        [col1,col2,col3,col4], pages
    ):
        with col:
            st.markdown(f"""
            <div class="lk-card"
            style="text-align:center;
            min-height:120px">
                <div style="font-size:2em">
                    {icon}
                </div>
                <div style="font-weight:700;
                color:#0F6E56; margin:4px 0">
                    {title}
                </div>
                <div style="font-size:0.8em;
                color:#888">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

else:
    # ── Quick result preview on home ──────────────
    q   = st.session_state["last_query"]
    pct = nilai_to_percentile(q["nilai_utbk"])

    st.info(
        f"✅ Hasil tersedia untuk nilai "
        f"**{q['nilai_utbk']:.1f}** "
        f"(Top {pct['top_pct']:.1f}% Nasional). "
        f"Buka halaman **🎯 Rekomendasi** "
        f"di sidebar untuk melihat detail."
    )

    col1, col2 = st.columns([2,1])
    with col1:
        st.markdown(f"""
        <div class="lk-card">
            <h3 style="color:#0F6E56; margin:0 0 12px">
                📊 Ringkasan Profil Kamu
            </h3>
            <table style="width:100%;
            border-collapse:collapse">
                <tr>
                    <td style="padding:6px 0;
                    color:#888; width:45%">
                        Nilai UTBK
                    </td>
                    <td style="font-weight:600">
                        {q["nilai_utbk"]:.1f}
                    </td>
                </tr>
                <tr>
                    <td style="padding:6px 0;
                    color:#888">Posisi Nasional</td>
                    <td style="font-weight:600;
                    color:#0F6E56">
                        Top {pct["top_pct"]:.1f}%
                    </td>
                </tr>
                <tr>
                    <td style="padding:6px 0;
                    color:#888">Kategori</td>
                    <td>{pct["kategori"]}</td>
                </tr>
                <tr>
                    <td style="padding:6px 0;
                    color:#888">Jenis Kelamin</td>
                    <td>{q["gender"].title()}</td>
                </tr>
                <tr>
                    <td style="padding:6px 0;
                    color:#888">Akreditasi Sekolah</td>
                    <td>{q["school_akreditasi"]}</td>
                </tr>
            </table>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        threshold = CFG["UTBK_2026"][
            "threshold_lulus"
        ]
        gap = q["nilai_utbk"] - threshold
        gap_text = (
            f"+{gap:.1f} di atas threshold lulus"
            if gap >= 0
            else f"{gap:.1f} di bawah threshold lulus"
        )
        gap_color = "#0F6E56" if gap >= 0                     else "#D85A30"
        st.markdown(f"""
        <div class="lk-card" style="
        text-align:center; padding:24px">
            <div style="font-size:0.85em;
            color:#888; margin-bottom:8px">
                Est. Pesaing Nasional
            </div>
            <div style="font-size:2em;
            font-weight:700; color:#185FA5">
                {pct["est_rank"]:,}
            </div>
            <div style="font-size:0.8em;
            color:#888">
                orang di atas kamu
            </div>
            <hr style="margin:12px 0;
            border-color:#E8E8E4">
            <div style="font-size:0.8em;
            color:{gap_color}; font-weight:600">
                {gap_text}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    👉 **Langkah selanjutnya:**
    Klik **🎯 Rekomendasi** di sidebar
    untuk melihat 10 rekomendasi lengkap
    dan strategi 4 pilihan SNBT 2026.
    """)