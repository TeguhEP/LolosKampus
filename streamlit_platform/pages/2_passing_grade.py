# pages/2_passing_grade.py
# Halaman Preview Passing Grade

import os
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from utils import (
    load_pg_ref, load_ptn_list, load_prodi_list,
    load_ptn_index, nilai_to_percentile,
)

st.set_page_config(
    page_title = "Passing Grade — LolosKampus",
    page_icon  = "\U0001f50d",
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
    margin-bottom: 10px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────
st.markdown(
    "<h2 style='color:#0F6E56;margin-bottom:4px'>"
    "\U0001f50d Preview Passing Grade</h2>"
    "<p style='color:#888;margin-bottom:8px'>"
    "Estimasi nilai minimum untuk masuk ke "
    "program studi atau universitas tertentu</p>",
    unsafe_allow_html=True,
)

st.info(
    "\u26a0\ufe0f **Disclaimer:** Passing grade "
    "adalah **estimasi** berdasarkan data historis "
    "SNPMB dan komunitas Schoolfess. "
    "Bukan angka resmi dari PTN/SNPMB."
)

# ── Load data ─────────────────────────────────────
df_pg = load_pg_ref()
for col in df_pg.select_dtypes("category").columns:
    df_pg[col] = df_pg[col].astype(str)

# ── User nilai context ────────────────────────────
nilai_user = st.session_state.get("nilai_utbk", None)
if nilai_user:
    pct = nilai_to_percentile(nilai_user)
    st.markdown(
        "<div style='background:#F0FAF5;"
        "border-radius:8px;padding:10px 16px;"
        "border-left:3px solid #0F6E56;"
        "margin-bottom:16px'>"
        "<span style='color:#0F6E56;font-weight:600'>"
        "Nilai UTBK kamu: " + str(nilai_user) + "</span>"
        "<span style='color:#666;font-size:0.9em'>"
        " (Top " + str(pct["top_pct"]) + "% — "
        + pct["kategori"] + ")"
        "</span></div>",
        unsafe_allow_html=True,
    )

st.divider()

# ── Filter mode ───────────────────────────────────
filter_mode = st.radio(
    "Filter berdasarkan:",
    ["\U0001f3db\ufe0f Universitas",
     "\U0001f4da Program Studi"],
    horizontal=True,
    label_visibility="collapsed",
)


def classify_pg_status(pg_val, nilai_user):
    """Classify PG into 4 tiers based on gap."""
    if nilai_user is None:
        return "INFO", "#888780", "#F5F5F0"
    gap = float(nilai_user) - float(pg_val or 0)
    if gap >= 40:
        return "SANGAT AMAN", "#0F6E56", "#E8F5F1"
    elif gap >= 10:
        return "AMAN", "#1D9E75", "#F0FAF5"
    elif gap >= -30:
        return "BERJUANG", "#BA7517", "#FEF9EC"
    else:
        return "GAMBLING", "#D85A30", "#FEF0EB"

STATUS_EMOJI_PG = {
    "SANGAT AMAN": "\U0001f7e2",
    "AMAN"       : "\u2705",
    "BERJUANG"   : "\u26a1",
    "GAMBLING"   : "\U0001f3b2",
    "INFO"       : "\u2139\ufe0f",
}

# ══════════════════════════════════════════════════
# MODE A: BY UNIVERSITY
# ══════════════════════════════════════════════════
if filter_mode == "\U0001f3db\ufe0f Universitas":

    col_sel, col_opt = st.columns([2, 1])

    with col_sel:
        ptn_list    = load_ptn_list()
        ptn_options = {
            p["nama_ptn"]: p["ptn_id"]
            for p in sorted(
                ptn_list,
                key=lambda x: (
                    x["tier"], x["nama_ptn"]
                )
            )
        }
        selected_ptn = st.selectbox(
            "Pilih Universitas:",
            list(ptn_options.keys()),
            key="pg_ptn_selector",
        )
        ptn_id_sel = ptn_options[selected_ptn]

    with col_opt:
        sort_by = st.selectbox(
            "Urutkan:",
            ["Peluang (Tinggi ke Rendah)",
             "Peluang (Rendah ke Tinggi)",
             "PG Estimasi (Tinggi ke Rendah)",
             "PG Estimasi (Rendah ke Tinggi)",
             "Rasio Keketatan",
             "Nama Prodi A-Z"],
            key="pg_sort_ptn",
        )
        jenjang_filter = st.multiselect(
            "Filter Jenjang:",
            ["Sarjana","Sarjana Terapan",
             "Diploma Tiga"],
            default=[],
            key="pg_jenjang_filter",
            placeholder="Semua jenjang",
        )

    df_ptn_pg = df_pg[
        df_pg["ptn_id"] == ptn_id_sel
    ].copy()

    if jenjang_filter:
        df_ptn_pg = df_ptn_pg[
            df_ptn_pg["jenjang"].isin(jenjang_filter)
        ]

    # Compute peluang gap
    df_ptn_pg["peluang_gap"] = (
        df_ptn_pg["passing_grade_est"].apply(
            lambda x: classify_pg_status(
                x, nilai_user
            )[0]
        )
    )
    df_ptn_pg["gap_val"] = (
        float(nilai_user or 0)
        - df_ptn_pg["passing_grade_est"]
    )
    # Status filter
    status_opts = [
        "SANGAT AMAN","AMAN",
        "BERJUANG","GAMBLING"
    ]
    if nilai_user:
        sel_status_a = st.multiselect(
            "Filter Status Peluang:",
            status_opts,
            default=status_opts,
            key="pg_sta_a",
        )
        if sel_status_a:
            df_ptn_pg = df_ptn_pg[
                df_ptn_pg["peluang_gap"]
                .isin(sel_status_a)
            ]
    sort_map = {
        "Peluang (Tinggi ke Rendah)":
            ("gap_val", False),
        "Peluang (Rendah ke Tinggi)":
            ("gap_val", True),
        "PG Estimasi (Tinggi ke Rendah)":
            ("passing_grade_est", False),
        "PG Estimasi (Rendah ke Tinggi)":
            ("passing_grade_est", True),
        "Rasio Keketatan":
            ("rasio_keketatan", False),
        "Nama Prodi A-Z":
            ("nama_prodi", True),
    }
    sc, sa = sort_map.get(
        sort_by,
        ("passing_grade_est", False)
    )
    df_ptn_pg = df_ptn_pg.sort_values(
        sc, ascending=sa
    ).reset_index(drop=True)

    if len(df_ptn_pg) == 0:
        st.warning(
            "Tidak ada data untuk " + selected_ptn
        )
    else:
        avg_pg  = df_ptn_pg["passing_grade_est"].mean()
        min_pg  = df_ptn_pg["passing_grade_est"].min()
        avg_ras = df_ptn_pg["rasio_keketatan"].mean()

        c1, c2, c3, c4 = st.columns(4)
        metrics = [
            ("Program Studi", str(len(df_ptn_pg))),
            ("PG Rata-rata",  str(int(avg_pg))),
            ("PG Terendah",   str(int(min_pg))),
            ("Avg Rasio",     str(round(avg_ras,1)) + "x"),
        ]
        for col, (label, val) in zip(
            [c1,c2,c3,c4], metrics
        ):
            with col:
                st.markdown(
                    "<div class='lk-card' "
                    "style='text-align:center;"
                    "padding:12px'>"
                    "<div style='font-size:1.4em;"
                    "font-weight:700;color:#0F6E56'>"
                    + val + "</div>"
                    "<div style='font-size:0.78em;"
                    "color:#888'>" + label + "</div>"
                    "</div>",
                    unsafe_allow_html=True,
                )

        # Bar chart
        df_chart = df_ptn_pg.head(25).copy()
        # Cap PG values to realistic range
        df_chart["passing_grade_est"] = (
            df_chart["passing_grade_est"]
            .clip(400, 820)
        )
        df_chart["reachable"] = (
            df_chart["passing_grade_est"]
            <= (nilai_user or 9999)
        )

        fig = go.Figure()
        for reachable, color, name in [
            (True,  "#0F6E56", "Bisa dijangkau"),
            (False, "#D85A30", "Di atas nilai kamu"),
        ]:
            mask = df_chart["reachable"] == reachable
            if mask.any():
                fig.add_trace(go.Bar(
                    x=df_chart[mask]["passing_grade_est"],
                    y=df_chart[mask]["nama_prodi"].str[:35],
                    orientation="h",
                    name=name,
                    marker_color=color,
                    marker_opacity=0.8,
                    text=df_chart[mask][
                        "passing_grade_est"
                    ].round(0).astype(int),
                    textposition="outside",
                ))

        if nilai_user and float(nilai_user) > 0:
            fig.add_vline(
                x=float(nilai_user),
                line_dash="dash",
                line_color="#185FA5",
                line_width=2.5,
                annotation_text=(
                    "Nilai kamu: "
                    + str(int(float(nilai_user)))
                ),
                annotation_position="top right",
                annotation_font_color="#185FA5",
                annotation_font_size=11,
            )

        fig.update_layout(
            title="Estimasi PG — " + selected_ptn,
            xaxis_title="PG Estimasi",
            height=max(350, len(df_chart) * 26 + 100),
            margin=dict(l=10, r=80, t=50, b=40),
            plot_bgcolor="#FAFAF8",
            paper_bgcolor="#FAFAF8",
            xaxis=dict(
                range=[380, 850],
                title="PG Estimasi",
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom", y=1.02,
                xanchor="right", x=1,
            ),
        )
        st.plotly_chart(fig, use_container_width=True)

        # Detail cards
        st.markdown(
            "#### \U0001f4cb Detail — " + selected_ptn
        )
        for _, row in df_ptn_pg.iterrows():
            pg_val    = float(row.get(
                "passing_grade_est", 0) or 0)
            pg_low    = int(row.get("pg_low",
                           pg_val - 30))
            pg_high   = int(row.get("pg_high",
                           pg_val + 30))
            conf      = str(row.get(
                "pg_confidence","Estimasi"))
            reachable = pg_val <= (nilai_user or 9999)
            ri        = "\u2705" if reachable else "\u274c"
            rc        = "#0F6E56" if reachable else "#D85A30"

            trend_map = {
                "Rising" : "\U0001f4c8 Naik",
                "Falling": "\U0001f4c9 Turun",
                "Stable" : "\u27a1\ufe0f Stabil",
            }
            trend_str = str(row.get("peminat_trend",""))
            t_label   = trend_map.get(
                trend_str, "\u2753 N/A"
            )
            conf_color = {
                "Tinggi \u2605\u2605\u2605": "#0F6E56",
                "Sedang \u2605\u2605"       : "#BA7517",
                "Rendah \u2605"              : "#D85A30",
                "Estimasi"                    : "#888",
            }.get(conf, "#888")

            st.markdown(
                "<div class='lk-card' "
                "style='padding:12px 16px;"
                "border-left:4px solid " + rc + "'>"
                "<div style='display:flex;"
                "justify-content:space-between;"
                "align-items:flex-start'>"
                "<div style='flex:1'>"
                "<div style='font-weight:700;"
                "color:#222;font-size:0.95em'>"
                + ri + " " + str(row["nama_prodi"])
                + "</div>"
                "<div style='font-size:0.78em;"
                "color:#888;margin-top:2px'>"
                + str(row["jenjang"])
                + " &bull; DT: "
                + str(int(row.get(
                    "daya_tampung_2026", 0)))
                + " &bull; Rasio: "
                + str(round(float(row.get(
                    "rasio_keketatan", 0)), 1))
                + "x</div>"
                "<div style='font-size:0.78em;"
                "margin-top:4px;color:#666'>"
                + t_label
                + " &nbsp;&bull;&nbsp; "
                "<span style='color:" + conf_color + "'>"
                "Data: " + conf + "</span>"
                "</div>"
                "</div>"
                "<div style='text-align:right;"
                "margin-left:20px;flex-shrink:0'>"
                "<div style='font-size:1.5em;"
                "font-weight:700;color:" + rc + "'>"
                + str(int(pg_val)) + "</div>"
                "<div style='font-size:0.72em;"
                "color:#888'>"
                + str(pg_low) + "–" + str(pg_high)
                + "</div>"
                "<div style='font-size:0.7em;"
                "color:#888'>PG Est</div>"
                "</div>"
                "</div></div>",
                unsafe_allow_html=True,
            )

        # Download
        dl_cols = [
            c for c in [
                "nama_prodi","jenjang",
                "passing_grade_est",
                "pg_low","pg_high",
                "pg_confidence",
                "rasio_keketatan",
                "daya_tampung_2026",
                "peminat_2025",
                "peminat_trend",
            ] if c in df_ptn_pg.columns
        ]
        st.download_button(
            "\U0001f4e5 Download CSV",
            df_ptn_pg[dl_cols].to_csv(index=False),
            "pg_" + selected_ptn.replace(" ","_")
            + ".csv",
            "text/csv",
            use_container_width=True,
        )

# ══════════════════════════════════════════════════
# MODE B: BY PRODI
# ══════════════════════════════════════════════════
else:
    col_sel2, col_opt2 = st.columns([2, 1])

    with col_sel2:
        prodi_list  = load_prodi_list()
        prodi_names = sorted(set(
            p["nama_prodi"] for p in prodi_list
        ))
        search_pg = st.text_input(
            "Cari nama program studi:",
            placeholder="Contoh: Kedokteran, Hukum",
            key="pg_prodi_search",
        )
        if search_pg:
            filtered_pg = [
                n for n in prodi_names
                if search_pg.lower() in n.lower()
            ]
        else:
            filtered_pg = prodi_names

        if not filtered_pg:
            st.warning(
                "Prodi '" + search_pg
                + "' tidak ditemukan"
            )
            selected_prodi_pg = None
        else:
            selected_prodi_pg = st.selectbox(
                "Pilih Program Studi:",
                filtered_pg,
                key="pg_prodi_selector",
            )

    with col_opt2:
        sort_by2 = st.selectbox(
            "Urutkan:",
            ["Peluang (Tinggi ke Rendah)",
             "Peluang (Rendah ke Tinggi)",
             "PG Estimasi (Tinggi ke Rendah)",
             "PG Estimasi (Rendah ke Tinggi)",
             "Tier PTN",
             "Rasio Keketatan"],
            key="pg_sort_prodi",
        )
        tier_filter_pg = st.multiselect(
            "Filter Tier:",
            ["Tier 1 — Elite",
             "Tier 2 — Regional",
             "Tier 3 — Lokal"],
            default=[],
            key="pg_tier_filter",
            placeholder="Semua tier",
        )

    if selected_prodi_pg:
        df_prodi_pg = df_pg[
            df_pg["nama_prodi"].str.lower()
            == selected_prodi_pg.lower()
        ].copy()

        if tier_filter_pg:
            df_prodi_pg = df_prodi_pg[
                df_prodi_pg["tier_label"].isin(
                    tier_filter_pg
                )
            ]

        df_prodi_pg["peluang_gap"] = (
            df_prodi_pg["passing_grade_est"]
            .apply(
                lambda x: classify_pg_status(
                    x, nilai_user
                )[0]
            )
        )
        df_prodi_pg["gap_val"] = (
            float(nilai_user or 0)
            - df_prodi_pg["passing_grade_est"]
        )
        if nilai_user:
            sel_status_b = st.multiselect(
                "Filter Status Peluang:",
                ["SANGAT AMAN","AMAN",
                 "BERJUANG","GAMBLING"],
                default=["SANGAT AMAN",
                         "AMAN","BERJUANG",
                         "GAMBLING"],
                key="pg_stb_b",
            )
            if sel_status_b:
                df_prodi_pg = df_prodi_pg[
                    df_prodi_pg["peluang_gap"]
                    .isin(sel_status_b)
                ]
        sort_map2 = {
            "Peluang (Tinggi ke Rendah)":
                ("gap_val", False),
            "Peluang (Rendah ke Tinggi)":
                ("gap_val", True),
            "PG Estimasi (Tinggi ke Rendah)":
                ("passing_grade_est", False),
            "PG Estimasi (Rendah ke Tinggi)":
                ("passing_grade_est", True),
            "Tier PTN":
                ("tier", True),
            "Rasio Keketatan":
                ("rasio_keketatan", False),
        }
        sc2, sa2 = sort_map2.get(
            sort_by2,
            ("passing_grade_est", False)
        )
        df_prodi_pg = df_prodi_pg.sort_values(
            sc2, ascending=sa2
        ).reset_index(drop=True)

        if len(df_prodi_pg) == 0:
            st.warning(
                "Tidak ada data untuk "
                + selected_prodi_pg
            )
        else:
            n_reach = (
                df_prodi_pg["passing_grade_est"]
                <= (nilai_user or 9999)
            ).sum()
            avg_pg2 = df_prodi_pg[
                "passing_grade_est"
            ].mean()
            max_pg2 = df_prodi_pg[
                "passing_grade_est"
            ].max()

            c1,c2,c3,c4 = st.columns(4)
            for col, (label, val) in zip(
                [c1,c2,c3,c4],
                [
                    ("PTN Tersedia",
                     str(len(df_prodi_pg))),
                    ("PG Rata-rata",
                     str(int(avg_pg2))),
                    ("PG Tertinggi",
                     str(int(max_pg2))),
                    ("Bisa Dijangkau",
                     str(n_reach) + " PTN"
                     if nilai_user else "—"),
                ]
            ):
                with col:
                    st.markdown(
                        "<div class='lk-card' "
                        "style='text-align:center;"
                        "padding:12px'>"
                        "<div style='font-size:1.3em;"
                        "font-weight:700;"
                        "color:#0F6E56'>"
                        + val + "</div>"
                        "<div style='font-size:0.78em;"
                        "color:#888'>"
                        + label + "</div></div>",
                        unsafe_allow_html=True,
                    )

            # Bar chart
            df_chart2 = df_prodi_pg.copy()
            # Cap PG values to realistic range
            df_chart2["passing_grade_est"] = (
                df_chart2["passing_grade_est"]
                .clip(400, 820)
            )
            df_chart2["reachable"] = (
                df_chart2["passing_grade_est"]
                <= (nilai_user or 9999)
            )

            fig2 = go.Figure()
            for reachable, color, name in [
                (True,  "#0F6E56",
                 "Bisa dijangkau"),
                (False, "#D85A30",
                 "Di atas nilai kamu"),
            ]:
                mask = (
                    df_chart2["reachable"] == reachable
                )
                if mask.any():
                    fig2.add_trace(go.Bar(
                        x=df_chart2[mask][
                            "passing_grade_est"
                        ],
                        y=df_chart2[mask][
                            "nama_ptn"
                        ].str[:35],
                        orientation="h",
                        name=name,
                        marker_color=color,
                        marker_opacity=0.8,
                        text=df_chart2[mask][
                            "passing_grade_est"
                        ].round(0).astype(int),
                        textposition="outside",
                    ))

            if nilai_user and float(nilai_user) > 0:
                fig2.add_vline(
                    x=float(nilai_user),
                    line_dash="dash",
                    line_color="#185FA5",
                    line_width=2.5,
                    annotation_text=(
                        "Nilai kamu: "
                        + str(int(
                            float(nilai_user)
                        ))
                    ),
                    annotation_position="top right",
                    annotation_font_color="#185FA5",
                    annotation_font_size=11,
                )

            fig2.update_layout(
                title=(
                    "Estimasi PG — "
                    + selected_prodi_pg
                ),
                xaxis_title="PG Estimasi",
                height=max(
                    350,
                    len(df_chart2) * 26 + 100
                ),
                margin=dict(l=10,r=80,t=50,b=40),
                plot_bgcolor="#FAFAF8",
                paper_bgcolor="#FAFAF8",
                xaxis=dict(
                    range=[380, 850],
                    title="PG Estimasi",
                ),
                legend=dict(
                    orientation="h",
                    yanchor="bottom", y=1.02,
                    xanchor="right", x=1,
                ),
            )
            st.plotly_chart(
                fig2, use_container_width=True
            )

            # Detail cards
            st.markdown(
                "#### \U0001f4cb Detail PTN — "
                + selected_prodi_pg
            )
            tier_colors = {
                "Tier 1 — Elite"   : "#185FA5",
                "Tier 2 — Regional": "#378ADD",
                "Tier 3 — Lokal"   : "#888780",
            }
            for _, row in df_prodi_pg.iterrows():
                pg_val    = float(row.get(
                    "passing_grade_est", 0) or 0)
                pg_low    = int(row.get(
                    "pg_low", pg_val - 30))
                pg_high   = int(row.get(
                    "pg_high", pg_val + 30))
                conf      = str(row.get(
                    "pg_confidence","Estimasi"))
                reachable = (
                    pg_val <= (nilai_user or 9999)
                )
                ri = "\u2705" if reachable                      else "\u274c"
                rc = "#0F6E56" if reachable                      else "#D85A30"
                tc = tier_colors.get(
                    str(row.get("tier_label","")),
                    "#888"
                )
                conf_color = {
                    "Tinggi \u2605\u2605\u2605": "#0F6E56",
                    "Sedang \u2605\u2605"       : "#BA7517",
                    "Rendah \u2605"              : "#D85A30",
                    "Estimasi"                    : "#888",
                }.get(conf, "#888")

                st.markdown(
                    "<div class='lk-card' "
                    "style='padding:12px 16px;"
                    "border-left:4px solid " + rc + "'>"
                    "<div style='display:flex;"
                    "justify-content:space-between;"
                    "align-items:flex-start'>"
                    "<div style='flex:1'>"
                    "<div style='font-weight:700;"
                    "color:#222;font-size:0.95em'>"
                    + ri + " "
                    + str(row["nama_ptn"]) + "</div>"
                    "<div style='font-size:0.78em;"
                    "color:" + tc + ";"
                    "font-weight:600;"
                    "margin-top:2px'>"
                    + str(row.get("tier_label",""))
                    + "</div>"
                    "<div style='font-size:0.78em;"
                    "color:#888;margin-top:2px'>"
                    + str(row.get("wilayah",""))
                    + " &bull; Rasio: "
                    + str(round(float(row.get(
                        "rasio_keketatan", 0)), 1))
                    + "x &bull; "
                    "<span style='color:"
                    + conf_color + "'>"
                    "Data: " + conf
                    + "</span></div>"
                    "</div>"
                    "<div style='text-align:right;"
                    "margin-left:20px;flex-shrink:0'>"
                    "<div style='font-size:1.5em;"
                    "font-weight:700;color:" + rc + "'>"
                    + str(int(pg_val)) + "</div>"
                    "<div style='font-size:0.72em;"
                    "color:#888'>"
                    + str(pg_low) + "–"
                    + str(pg_high) + "</div>"
                    "<div style='font-size:0.7em;"
                    "color:#888'>PG Est</div>"
                    "</div>"
                    "</div></div>",
                    unsafe_allow_html=True,
                )

            # Download
            dl_cols2 = [
                c for c in [
                    "nama_ptn","tier_label",
                    "wilayah","provinsi",
                    "passing_grade_est",
                    "pg_low","pg_high",
                    "pg_confidence",
                    "rasio_keketatan",
                    "daya_tampung_2026",
                    "peminat_2025",
                ] if c in df_prodi_pg.columns
            ]
            st.download_button(
                "\U0001f4e5 Download CSV",
                df_prodi_pg[dl_cols2].to_csv(
                    index=False
                ),
                "pg_" + selected_prodi_pg.replace(
                    " ","_"
                ) + ".csv",
                "text/csv",
                use_container_width=True,
            )
