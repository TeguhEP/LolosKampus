# pages/1_rekomendasi.py
# Halaman Rekomendasi — 3 Mode

import os
import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from utils import (
    get_recommendations, get_prodi_by_ptn,
    DOMAIN_OPTIONS,
    get_ptn_by_prodi, nilai_to_percentile,
    load_ptn_list, load_prodi_list,
    load_ptn_index, load_prodi_index,
    STATUS_CONFIG, PORTFOLIO_OPTIONS,
    badge_html, tier_badge_html, trend_badge_html,
    format_number, needs_portfolio,
    JENJANG_OPTIONS, WILAYAH_OPTIONS, TIER_OPTIONS,
)

st.set_page_config(
    page_title = "Rekomendasi — LolosKampus",
    page_icon  = "🎯",
    layout     = "wide",
)

st.markdown("""
<style>
.main { background-color: #FAFAF8; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
.lk-card {
    background:white; border-radius:12px;
    padding:20px 24px; border:1px solid #E8E8E4;
    margin-bottom:12px;
    box-shadow:0 1px 3px rgba(0,0,0,0.05);
}
.rec-row {
    display:flex; align-items:center;
    padding:10px 0; border-bottom:1px solid #F0F0EC;
    gap:12px;
}
.rec-row:last-child { border-bottom:none; }
.rank-circle {
    width:32px; height:32px; border-radius:50%;
    background:#E8F5F1; color:#0F6E56;
    font-weight:700; font-size:0.9em;
    display:flex; align-items:center;
    justify-content:center; flex-shrink:0;
}
.prob-bar {
    height:6px; border-radius:3px;
    background:linear-gradient(
        90deg, #0F6E56, #1D9E75
    );
}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════
# HEADER
# ══════════════════════════════════════════════════
st.markdown("""
<h2 style="color:#0F6E56; margin-bottom:4px">
    🎯 Rekomendasi PTN
</h2>
<p style="color:#888; margin-bottom:20px">
    Temukan program studi terbaik sesuai
    nilai UTBK dan profilmu
</p>
""", unsafe_allow_html=True)

# ── Check if query is ready ───────────────────────
if "last_query" not in st.session_state or    not st.session_state.get("hasil_ready"):
    st.warning(
        "⚠️ Belum ada nilai yang diinputkan. "
        "Silakan isi nilai UTBK di sidebar "
        "halaman utama dan klik "
        "**Cari Rekomendasi**."
    )
    st.stop()

q         = st.session_state["last_query"]
nilai     = q["nilai_utbk"]
subtes    = q.get("subtes_scores", {})
gender    = q.get("gender","laki-laki")
school    = q.get("school_akreditasi",
                  "B / Baik Sekali")
f_jenjang     = q.get("filter_jenjang",["Semua"])
f_wilayah     = q.get("filter_wilayah",["Semua"])
f_tier        = q.get("filter_tier",[1,2,3])
f_domain      = q.get("filter_domain","semua")
pct_info  = nilai_to_percentile(nilai)

# ── Score summary bar ─────────────────────────────
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""
    <div class="lk-card" style="text-align:center;
    padding:16px">
        <div style="font-size:0.8em;color:#888">
            Nilai UTBK
        </div>
        <div style="font-size:1.8em;font-weight:700;
        color:#0F6E56">{nilai:.1f}</div>
    </div>""", unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="lk-card" style="text-align:center;
    padding:16px">
        <div style="font-size:0.8em;color:#888">
            Posisi Nasional
        </div>
        <div style="font-size:1.8em;font-weight:700;
        color:#185FA5">
            Top {pct_info["top_pct"]:.1f}%
        </div>
    </div>""", unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="lk-card" style="text-align:center;
    padding:16px">
        <div style="font-size:0.8em;color:#888">
            Kategori
        </div>
        <div style="font-size:1em;font-weight:600;
        color:#444;margin-top:4px">
            {pct_info["kategori"]}
        </div>
    </div>""", unsafe_allow_html=True)
with col4:
    lulus_c = "#0F6E56" if pct_info["lulus"]               else "#D85A30"
    lulus_t = "✅ Lulus Threshold"               if pct_info["lulus"]               else "❌ Bawah Threshold"
    st.markdown(f"""
    <div class="lk-card" style="text-align:center;
    padding:16px">
        <div style="font-size:0.8em;color:#888">
            Status
        </div>
        <div style="font-size:0.95em;
        font-weight:700;color:{lulus_c};
        margin-top:4px">{lulus_t}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# Use defaults for portfolio & choice
portfolio_val = PORTFOLIO_OPTIONS.get(
    list(PORTFOLIO_OPTIONS.keys())[0],
    "none"
)
choice_ord = 1

# ── Get recommendations ───────────────────────
with st.spinner("⏳ Mencari rekomendasi..."):
    result = get_recommendations(
        nilai_utbk        = nilai,
        subtes_scores     = subtes
                            if subtes else None,
        choice_order      = choice_ord
                            if "choice_ord"
                            in dir() else 1,
        school_akreditasi = school,
        portfolio_quality = portfolio_val
                            if "portfolio_val"
                            in dir() else "none",
        gender            = gender,
        filter_jenjang    = f_jenjang,
        filter_wilayah    = f_wilayah,
        filter_tier       = f_tier,
        filter_domain     = f_domain,
        top_n             = 30,
    )

if "error" in result:
    st.error(result["error"])
    st.stop()


# ── Top 10 Recommendations ────────────────────
col_main, col_strat = st.columns([3, 2])

with col_main:
    # Title updated after filter applied
    title_placeholder = st.empty()

    # ── Status filter ────────────────
    # Domain from sidebar via last_query

    col_sf1, col_sf2, col_sf3 = (
        st.columns([3, 2, 1])
    )
    with col_sf1:
        filter_status = st.multiselect(
            "Filter Status Peluang:",
            ["SANGAT AMAN","AMAN",
             "BERJUANG"],
            default=["SANGAT AMAN",
                     "AMAN","BERJUANG"],
            key="rec_status_filter",
        )
    with col_sf2:
        sort_prob = st.selectbox(
            "Urutkan Prob:",
            ["Tertinggi ↓",
             "Terendah ↑"],
            index=0,
            key="rec_sort_prob",
        )
    with col_sf3:
        show_n = st.selectbox(
            "Maks:",
            [10, 15, 20, 30],
            index=0,
            key="rec_show_n",
        )

    # Show active domain filter
    if f_domain != "semua":
        st.info(
            "\U0001f4da Domain aktif: **"
            + f_domain.capitalize()
            + "** — Ubah di sidebar"
        )

    top10 = result.get("top10", [])
    # Apply status filter
    if filter_status:
        top10 = [
            r for r in top10
            if r["status"]
            in filter_status
        ]

    # Get more recs if filtered count < show_n
    if len(top10) < show_n:
        # Re-fetch with larger pool
        result2 = get_recommendations(
            nilai_utbk        = nilai,
            subtes_scores     = subtes
                                if subtes
                                else None,
            choice_order      = choice_ord
                                if "choice_ord"
                                in dir()
                                else 1,
            school_akreditasi = school,
            portfolio_quality = portfolio_val
                                if "portfolio_val"
                                in dir()
                                else "none",
            gender            = gender,
            filter_jenjang    = f_jenjang,
            filter_wilayah    = f_wilayah,
            filter_tier       = f_tier,
            top_n             = show_n * 2,
            filter_domain     = f_domain,
        )
        top10_ext = result2.get("top10",[])
        if filter_status:
            top10_ext = [
                r for r in top10_ext
                if r["status"]
                in filter_status
            ]
        top10 = top10_ext

    # Sort by probability
    top10 = sorted(
        top10,
        key=lambda x: float(
            x.get("probability", 0)
        ),
        reverse=(
            sort_prob == "Tertinggi ↓"
        ),
    )
    top10 = top10[:show_n]

    # Update title with actual count
    title_placeholder.markdown(
        "#### 🏆 "
        + str(len(top10))
        + " Rekomendasi Terbaik"
    )

    if not top10:
        st.warning(
            "Tidak ada rekomendasi "
            "dengan filter tersebut. "
            "Coba ubah filter status."
        )
    else:
        for _i, rec in enumerate(top10):
            rec = dict(rec)
            rec["rank"] = _i + 1
            status  = rec["status"]
            cfg_s   = STATUS_CONFIG[status]
            prob    = rec["probability"]
            color   = cfg_s["color"]
            bg      = cfg_s["bg"]
            emoji   = cfg_s["emoji"]

            sf_star   = "★" if (
                pd.notna(rec.get("sf_n_samples"))
                and rec.get("sf_n_samples",0) >= 3
            ) else ""
            port_warn = "📋" if rec.get(
                "needs_portfolio"
            ) else ""
            gender_w  = "⚠️" if rec.get(
                "gender_warn"
            ) else ""
            trend_icon = {
                "Rising" : "📈",
                "Falling": "📉",
                "Stable" : "➡️",
            }.get(str(rec.get(
                "peminat_trend",""
            )), "❓")

            tags = ""
            if port_warn:
                tags += (
                    "<span style=\"font-size:"
                    "0.75em;color:#BA7517\">"
                    + port_warn
                    + " Portofolio</span> "
                )
            if gender_w:
                tags += (
                    "<span style=\"font-size:"
                    "0.75em;color:#D85A30\">"
                    + gender_w
                    + " Gender</span> "
                )
            if sf_star:
                tags += (
                    "<span style=\"font-size:"
                    "0.75em;color:#0F6E56\">"
                    + sf_star
                    + " Data SF</span>"
                )

            prob_bar = (
                "<div style=\"margin-top:8px;"
                "background:#F0F0EC;"
                "border-radius:4px;"
                "height:6px;overflow:hidden\">"
                "<div style=\"height:100%;width:"
                + str(min(prob, 97))
                + "%;background:linear-gradient("
                "90deg,"
                + color + "88,"
                + color
                + ");border-radius:4px\">"
                "</div></div>"
            )

            card_html = (
                "<div class=\"lk-card\" "
                "style=\"padding:14px 18px;"
                "border-left:4px solid "
                + color + "\">"

                "<div style=\"display:flex;"
                "align-items:center;"
                "justify-content:space-between;"
                "margin-bottom:6px\">"
                "<div>"
                "<span style=\"background:" + bg + ";"
                "color:" + color + ";"
                "border:1px solid " + color + ";"
                "border-radius:4px;"
                "padding:2px 8px;"
                "font-size:0.78em;"
                "font-weight:700\">"
                + emoji + " " + rec["tier_badge"]
                + "</span>"
                "<span style=\"font-size:0.75em;"
                "color:#888;margin-left:8px\">"
                "#" + str(rec["rank"])
                + "</span>"
                + (
                "<span style=\"font-size:"
                "0.72em;color:#888;"
                "margin-left:6px\">"
                "Prob: "
                + str(round(
                    float(rec.get(
                        "probability",0
                    )),1
                ))
                + "% — "
                + str(rec.get(
                    "prob_label",""
                ))
                + "</span>"
                if rec.get("prob_label")
                else ""
                )
                + "</div>"
                "<div style=\"font-size:1.3em;"
                "font-weight:700;color:" + color + "\">"
                + str(prob) + "%"
                + "</div></div>"

                "<div style=\"font-weight:700;"
                "font-size:1em;color:#222\">"
                + str(rec["nama_ptn"])
                + "</div>"

                "<div style=\"color:#444;"
                "font-size:0.95em;margin:2px 0\">"
                + str(rec["nama_prodi"])
                + "<span style=\"color:#888;"
                "font-size:0.85em\"> — "
                + str(rec["jenjang"])
                + "</span></div>"

                "<div style=\"display:flex;"
                "gap:8px;margin-top:6px;"
                "flex-wrap:wrap;"
                "align-items:center\">"
                "<span style=\"font-size:0.78em;"
                "color:#666\">🏛️ "
                + str(rec["tier_label"])
                + "</span>"
                "<span style=\"font-size:0.78em;"
                "color:#666\">📍 "
                + str(rec["wilayah"])
                + "</span>"
                "<span style=\"font-size:0.78em;"
                "color:#666\">"
                + trend_icon + " "
                + str(rec.get("peminat_trend",""))
                + "</span>"
                "<span style=\"font-size:0.78em;"
                "color:#666\">⚔️ "
                + str(round(float(
                    rec.get("rasio_keketatan",0)
                ),1)) + "x"
                + "</span>"
                + (
                "<span style=\"font-size:0.78em;"
                "color:#0F6E56;"
                "font-weight:600\">"
                "🎯 PG ~"
                + str(int(float(
                    rec.get(
                        "passing_grade_est",0
                    ) or 0
                )))
                + "</span>"
                if rec.get("passing_grade_est")
                and float(
                    rec.get(
                        "passing_grade_est",0
                    ) or 0
                ) > 0
                else ""
                )
                + tags
                + "</div>"
                + prob_bar
                + "</div>"
            )
            st.markdown(
                card_html,
                unsafe_allow_html=True,
            )

with col_strat:
    st.markdown(
        "#### 📋 Strategi 4 Pilihan SNBT"
    )
    st.markdown(
        "<small style='color:#888'>"
        "Berdasarkan aturan SNBT 2026: "
        "maks 2 akademik + min 1 vokasi "
        "jika pilih 4 prodi</small>",
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)

    strategy = result.get("strategy", [])
    if not strategy:
        st.warning("Strategi tidak tersedia.")
    else:
        for s in strategy:
            cfg_s = STATUS_CONFIG.get(
                s["status"],
                {"emoji":"?","color":"#888",
                 "bg":"#f5f5f5"}
            )
            # Pre-compute PG text
            _pg_val = float(
                s.get("passing_grade_est",0)
                or 0
            )
            pg_text_s = (
                " • 🎯 PG ~"
                + str(int(_pg_val))
                if _pg_val > 0
                else ""
            )
            st.markdown(f"""
            <div style="background:{cfg_s["bg"]};
            border:1px solid {cfg_s["color"]}40;
            border-radius:10px;
            padding:14px 16px;
            margin-bottom:10px">
                <div style="display:flex;
                align-items:center;
                justify-content:space-between;
                margin-bottom:6px">
                    <div style="
                    font-size:0.75em;
                    font-weight:700;
                    color:{cfg_s["color"]}">
                        PILIHAN {s["slot"]}
                        — {s["label"]}
                    </div>
                    <div style="
                    font-size:1.1em;
                    font-weight:700;
                    color:{cfg_s["color"]}">
                        {cfg_s["emoji"]}
                        {s["probability"]:.0f}%
                    </div>
                </div>
                <div style="font-weight:700;
                font-size:0.95em;color:#222">
                    {s["nama_ptn"]}
                </div>
                <div style="color:#555;
                font-size:0.88em;margin:2px 0">
                    {s["nama_prodi"]}
                </div>
                <div style="font-size:0.75em;
                color:#888;margin-top:4px">
                    {s["jenjang"]} •
                    {s["tier_label"]}{pg_text_s}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # SNBT reminder
    st.markdown("""
    <div style="background:#FEF9EC;
    border-radius:8px; padding:12px 14px;
    border:1px solid #BA751740;
    margin-top:8px">
        <div style="font-size:0.8em;
        font-weight:700;color:#BA7517;
        margin-bottom:6px">
            ⚠️ Aturan SNBT 2026
        </div>
        <div style="font-size:0.78em;
        color:#666;line-height:1.5">
            • Maks <strong>4 program studi
            </strong><br>
            • Jika 4 prodi: maks
            <strong>2 akademik</strong>,
            min <strong>1 D3</strong><br>
            • Urutan pilihan = prioritas<br>
            • Prodi seni/olahraga wajib
            <strong>portofolio</strong>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Download strategy
    if strategy:
        strat_df = pd.DataFrame(strategy)[[
            "slot","label","nama_ptn",
            "nama_prodi","jenjang",
            "probability"
        ]]
        strat_df.columns = [
            "Pilihan","Status","PTN",
            "Program Studi","Jenjang","Prob%"
        ]
        st.download_button(
            "📥 Download Strategi (.csv)",
            strat_df.to_csv(index=False),
            "strategi_snbt2026.csv",
            "text/csv",
            use_container_width=True,
        )

# ══════════════════════════════════════════════════
# TAB 2 — BY UNIVERSITY
# ══════════════════════════════════════════════════