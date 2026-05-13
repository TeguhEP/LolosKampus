# pages/3_peta_ptn.py
# Halaman Peta PTN Interaktif

import os
import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import sys
import folium
from streamlit_folium import st_folium
import plotly.express as px
import plotly.graph_objects as go

sys.path.insert(0, str(Path(__file__).parent.parent))
from utils import (
    load_ptn_index, load_app_data,
    format_number,
)

st.set_page_config(
    page_title = "Peta PTN — LolosKampus",
    page_icon  = "🗺️",
    layout     = "wide",
)

st.markdown("""
<style>
.main { background-color: #FAFAF8; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
.lk-card {
    background:white; border-radius:12px;
    padding:16px 20px; border:1px solid #E8E8E4;
    margin-bottom:10px;
    box-shadow:0 1px 3px rgba(0,0,0,0.05);
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<h2 style="color:#0F6E56; margin-bottom:4px">
    🗺️ Peta Sebaran PTN Indonesia
</h2>
<p style="color:#888; margin-bottom:16px">
    Visualisasi lokasi dan karakteristik
    75 PTN di seluruh Indonesia
</p>
""", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────
df_ptn = load_ptn_index()
df_app = load_app_data()

for col in df_ptn.select_dtypes("category").columns:
    df_ptn[col] = df_ptn[col].astype(str)
for col in df_app.select_dtypes("category").columns:
    df_app[col] = df_app[col].astype(str)

# ── PTN Coordinates ───────────────────────────────
PTN_COORDS = {
    "Universitas Indonesia"               : (-6.3615,  106.8275),
    "Institut Teknologi Bandung"          : (-6.8915,  107.6107),
    "Universitas Gadjah Mada"             : (-7.7714,  110.3781),
    "Institut Pertanian Bogor"            : (-6.5591,  106.7292),
    "Institut Teknologi Sepuluh Nopember" : (-7.2756,  112.7974),
    "Universitas Airlangga"               : (-7.2693,  112.7508),
    "Universitas Brawijaya"               : (-7.9513,  112.6145),
    "Universitas Diponegoro"              : (-7.0497,  110.4380),
    "Universitas Padjadjaran"             : (-6.9027,  107.6152),
    "Universitas Sebelas Maret"           : (-7.5614,  110.8568),
    "Universitas Sumatera Utara"          : (3.5652,    98.6785),
    "Universitas Hasanuddin"              : (-5.1321,  119.4870),
    "Universitas Andalas"                 : (-0.9152,  100.4565),
    "Universitas Negeri Yogyakarta"       : (-7.7703,  110.3861),
    "Universitas Pendidikan Indonesia"    : (-6.8576,  107.5985),
    "Universitas Negeri Malang"           : (-7.9440,  112.6186),
    "Universitas Negeri Semarang"         : (-7.0263,  110.3892),
    "Universitas Negeri Jakarta"          : (-6.2003,  106.8980),
    "Universitas Negeri Surabaya"         : (-7.3111,  112.7312),
    "Universitas Syiah Kuala"             : (5.5704,    95.3717),
    "Universitas Sriwijaya"               : (-3.0453,  104.7823),
    "Universitas Jember"                  : (-8.1675,  113.7003),
    "Universitas Jenderal Soedirman"      : (-7.4210,  109.2370),
    "Universitas Lampung"                 : (-5.3664,  105.2423),
    "Universitas Riau"                    : (0.4708,   101.3759),
    "Universitas Tanjungpura"             : (-0.0522,  109.3434),
    "Universitas Udayana"                 : (-8.7965,  115.1693),
    "Universitas Negeri Makassar"         : (-5.1481,  119.4327),
    "Universitas Negeri Medan"            : (3.5867,    98.6534),
    "Universitas Negeri Padang"           : (-0.9381,  100.3617),
    "Universitas Mataram"                 : (-8.5847,  116.1171),
    "Universitas Negeri Manado"           : (1.4748,   124.8421),
    "Universitas Sam Ratulangi"           : (1.4585,   124.8267),
    "Universitas Haluoleo"                : (-4.0435,  122.5201),
    "Universitas Tadulako"                : (-0.8977,  119.8789),
    "Universitas Pattimura"               : (-3.6912,  128.1943),
    "Universitas Lambung Mangkurat"       : (-3.3183,  114.5921),
    "Universitas Mulawarman"              : (0.4386,   117.1429),
    "Universitas Palangka Raya"           : (-2.2161,  113.9162),
    "Universitas Bengkulu"                : (-3.8082,  102.2653),
    "Universitas Jambi"                   : (-1.6101,  103.6131),
    "Universitas Nusa Cendana"            : (-10.1772, 123.6071),
    "Universitas Cenderawasih"            : (-2.5732,  140.5180),
    "Universitas Papua"                   : (-0.8615,  134.0779),
    "Universitas Khairun"                 : (0.7996,   127.3790),
    "Universitas Borneo Tarakan"          : (3.3215,   117.5892),
    "Universitas Tidar"                   : (-7.4776,  110.2164),
    "Universitas Negeri Gorontalo"        : (0.5435,   123.0595),
    "Universitas Sultan Ageng Tirtayasa"  : (-6.1213,  106.1500),
    "Universitas Siliwangi"               : (-7.3488,  108.2107),
    "Universitas Singaperbangsa"          : (-6.3697,  107.2950),
    "Institut Teknologi Kalimantan"       : (1.2654,   116.8527),
    "Institut Teknologi Sumatera"         : (-5.3635,  105.2401),
    "Universitas Bangka Belitung"         : (-2.1308,  106.1161),
    "Universitas Samudra"                 : (4.5323,    97.9200),
    "Universitas Malikussaleh"            : (5.1755,    97.1358),
    "Universitas Teuku Umar"              : (4.1330,    96.2044),
    "Universitas Riau Kepulauan"          : (1.0636,   104.0305),
    "Universitas Maritim Raja Ali Haji"   : (0.9184,   104.4629),
    "Institut Teknologi Bj. Habibie"      : (-4.0435,  122.5201),
    "Politeknik Negeri Bandung"           : (-6.9074,  107.6345),
    "Politeknik Negeri Jakarta"           : (-6.3615,  106.8275),
    "Politeknik Negeri Semarang"          : (-6.9922,  110.4204),
    "Politeknik Negeri Malang"            : (-7.9440,  112.6186),
    "Politeknik Negeri Ujung Pandang"     : (-5.1321,  119.4870),
    "Politeknik Pertanian Negeri Kupang"  : (-10.1772, 123.6071),
}

df_ptn["lat"] = df_ptn["nama_ptn"].map(
    lambda x: PTN_COORDS.get(x,(None,None))[0]
)
df_ptn["lon"] = df_ptn["nama_ptn"].map(
    lambda x: PTN_COORDS.get(x,(None,None))[1]
)
df_map = df_ptn[df_ptn["lat"].notna()].copy()

# ══════════════════════════════════════════════════
# TABS
# ══════════════════════════════════════════════════
tab1, tab2, tab3 = st.tabs([
    "🗺️ Peta Interaktif",
    "📊 Statistik Regional",
    "🏛️ Profil PTN",
])

# ══════════════════════════════════════════════════
# TAB 1: INTERACTIVE MAP
# ══════════════════════════════════════════════════
with tab1:
    col_ctrl, col_map = st.columns([1, 3])

    with col_ctrl:
        st.markdown("**Filter Peta**")

        show_tier = st.multiselect(
            "Tampilkan Tier:",
            [1, 2, 3],
            default=[1, 2, 3],
            format_func=lambda x: {
                1:"Tier 1 Elite",
                2:"Tier 2 Regional",
                3:"Tier 3 Lokal",
            }[x],
            key="map_tier",
        )
        show_labels = st.checkbox(
            "Tampilkan nama PTN",
            value=False,
            key="map_labels",
        )

        st.markdown("---")
        st.markdown("**Legenda:**")
        for tier, label, color in [
            (1,"Tier 1 — Elite",   "#185FA5"),
            (2,"Tier 2 — Regional","#378ADD"),
            (3,"Tier 3 — Lokal",   "#9EC8F5"),
        ]:
            st.markdown(
                f'''<div style="display:flex;
                align-items:center;gap:8px;
                margin-bottom:6px">
                    <div style="width:14px;
                    height:14px;border-radius:50%;
                    background:{color}"></div>
                    <span style="font-size:0.85em">
                        {label}
                    </span>
                </div>''',
                unsafe_allow_html=True,
            )

        st.markdown("---")
        st.markdown(
            f"**{len(df_map)} PTN** dipetakan"
        )
        for t in [1,2,3]:
            n = (df_map["tier"]==str(t)).sum()
            st.markdown(
                f"<small style='color:#888'>"
                f"Tier {t}: {n} PTN</small>",
                unsafe_allow_html=True,
            )

    with col_map:
        df_filtered = df_map[
            df_map["tier"].astype(int).isin(
                show_tier
            )
        ]

        TIER_COLORS = {
            1:"#185FA5",
            2:"#378ADD",
            3:"#9EC8F5",
        }

        m = folium.Map(
            location=[-2.5, 118.0],
            zoom_start=5,
            tiles="CartoDB positron",
        )

        for _, row in df_filtered.iterrows():
            tier  = int(row["tier"])
            color = TIER_COLORS.get(tier,"#888")
            r_size = max(
                6, min(14, int(row["n_prodi"])/8)
            )

            popup_html = f"""
            <div style="font-family:sans-serif;
            min-width:180px;padding:4px">
                <b style="color:{color}">
                    {row["nama_ptn"]}
                </b><br>
                <small style="color:#888">
                    {row["tier_label"]}
                </small>
                <hr style="margin:4px 0">
                <small>
                    📚 {int(row["n_prodi"])}
                    Prodi<br>
                    📍 {row["wilayah"]}<br>
                    ⚔️ Avg rasio:
                    {row["avg_rasio"]:.1f}x<br>
                    🎯 Avg PG:
                    {int(row["avg_pg_est"])}
                </small>
            </div>
            """

            folium.CircleMarker(
                location=[row["lat"], row["lon"]],
                radius=r_size,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.75,
                popup=folium.Popup(
                    popup_html, max_width=220
                ),
                tooltip=row["nama_ptn"],
            ).add_to(m)

            if show_labels:
                folium.Marker(
                    location=[
                        row["lat"]+0.25,
                        row["lon"],
                    ],
                    icon=folium.DivIcon(
                        html=(
                            f'<div style="font-size:'
                            f'9px;color:{color};'
                            f'font-weight:600;'
                            f'white-space:nowrap">'
                            f'{row["nama_ptn"][:22]}'
                            f'</div>'
                        ),
                        icon_size=(160,18),
                        icon_anchor=(0,0),
                    ),
                ).add_to(m)

        st_folium(
            m,
            use_container_width=True,
            height=520,
            returned_objects=[],
        )
        st.caption(
            f"📌 {len(df_filtered)} PTN "
            f"ditampilkan. Klik marker untuk "
            f"info detail."
        )

# ══════════════════════════════════════════════════
# TAB 2: REGIONAL STATS
# ══════════════════════════════════════════════════
with tab2:
    reg = df_ptn.groupby("wilayah").agg(
        n_ptn         = ("ptn_id","count"),
        n_prodi       = ("n_prodi","sum"),
        avg_rasio     = ("avg_rasio","mean"),
        avg_pg_est    = ("avg_pg_est","mean"),
        total_peminat = ("total_peminat","sum"),
        total_dt      = ("total_dt_2026","sum"),
    ).reset_index().sort_values(
        "avg_pg_est", ascending=False
    )

    col1, col2 = st.columns(2)
    with col1:
        fig1 = px.bar(
            reg.sort_values("n_ptn"),
            x="n_ptn", y="wilayah",
            orientation="h",
            title="Jumlah PTN per Wilayah",
            color="n_ptn",
            color_continuous_scale=[
                "#B5D4F4","#185FA5"
            ],
            text="n_ptn",
        )
        fig1.update_traces(
            textposition="outside"
        )
        fig1.update_layout(
            height=350,
            showlegend=False,
            coloraxis_showscale=False,
            plot_bgcolor="#FAFAF8",
            paper_bgcolor="#FAFAF8",
            margin=dict(l=10,r=40,t=40,b=10),
        )
        st.plotly_chart(
            fig1, use_container_width=True
        )

    with col2:
        fig2 = px.bar(
            reg,
            x="wilayah",
            y="avg_pg_est",
            title="Rata-rata PG Est per Wilayah",
            color="avg_pg_est",
            color_continuous_scale=[
                "#9FE1CB","#0F6E56"
            ],
            text=reg["avg_pg_est"]
                .round(0).astype(int),
        )
        fig2.update_traces(
            textposition="outside"
        )
        fig2.update_layout(
            height=350,
            showlegend=False,
            coloraxis_showscale=False,
            plot_bgcolor="#FAFAF8",
            paper_bgcolor="#FAFAF8",
            margin=dict(l=10,r=10,t=40,b=10),
            xaxis_tickangle=-30,
        )
        st.plotly_chart(
            fig2, use_container_width=True
        )

    st.markdown("#### 📋 Ringkasan Per Wilayah")
    reg_display = reg.copy()
    reg_display["avg_rasio"] = (
        reg_display["avg_rasio"].round(1)
    )
    reg_display["avg_pg_est"] = (
        reg_display["avg_pg_est"]
        .round(0).astype(int)
    )
    reg_display.columns = [
        "Wilayah","PTN","Prodi",
        "Avg Rasio","Avg PG Est",
        "Total Peminat","Total DT 2026",
    ]
    st.dataframe(
        reg_display,
        use_container_width=True,
        hide_index=True,
    )

# ══════════════════════════════════════════════════
# TAB 3: PTN PROFILES
# ══════════════════════════════════════════════════
with tab3:
    col_f, col_s = st.columns([1, 3])

    with col_f:
        tier_sel = st.selectbox(
            "Filter Tier:",
            ["Semua","Tier 1 — Elite",
             "Tier 2 — Regional",
             "Tier 3 — Lokal"],
            key="profile_tier",
        )
        wilayah_sel = st.selectbox(
            "Filter Wilayah:",
            ["Semua"] + sorted(
                df_ptn["wilayah"].unique()
            ),
            key="profile_wilayah",
        )
        sort_sel = st.selectbox(
            "Urutkan:",
            ["PG Estimasi ↓",
             "PG Estimasi ↑",
             "Rasio Keketatan ↓",
             "Rasio Keketatan ↑",
             "Jumlah Prodi ↓",
             "Jumlah Prodi ↑",
             "Nama PTN A-Z",
             "Nama PTN Z-A"],
            key="profile_sort",
        )

    df_prof = df_ptn.copy()
    if tier_sel != "Semua":
        df_prof = df_prof[
            df_prof["tier_label"] == tier_sel
        ]
    if wilayah_sel != "Semua":
        df_prof = df_prof[
            df_prof["wilayah"] == wilayah_sel
        ]

    sort_map = {
        "PG Estimasi ↓"     : ("avg_pg_est", False),
        "PG Estimasi ↑"     : ("avg_pg_est", True),
        "Rasio Keketatan ↓" : ("avg_rasio",  False),
        "Rasio Keketatan ↑" : ("avg_rasio",  True),
        "Jumlah Prodi ↓"    : ("n_prodi",    False),
        "Jumlah Prodi ↑"    : ("n_prodi",    True),
        "Nama PTN A-Z"      : ("nama_ptn",   True),
        "Nama PTN Z-A"      : ("nama_ptn",   False),
    }
    sc, sa = sort_map[sort_sel]
    df_prof = df_prof.sort_values(
        sc, ascending=sa
    ).reset_index(drop=True)

    with col_s:
        st.markdown(
            f"**{len(df_prof)} PTN** ditemukan"
        )

    TIER_COLOR_MAP = {
        "Tier 1 — Elite"   : "#185FA5",
        "Tier 2 — Regional": "#378ADD",
        "Tier 3 — Lokal"   : "#888780",
    }

    for _, row in df_prof.iterrows():
        tc = TIER_COLOR_MAP.get(
            str(row["tier_label"]),"#888"
        )
        st.markdown(f"""
        <div class="lk-card"
        style="padding:14px 18px;
        border-left:4px solid {tc}">
            <div style="display:flex;
            justify-content:space-between;
            align-items:flex-start">
                <div>
                    <div style="font-weight:700;
                    font-size:1em;color:#222">
                        {row["nama_ptn"]}
                    </div>
                    <div style="font-size:0.78em;
                    color:{tc};font-weight:600;
                    margin-top:2px">
                        {row["tier_label"]}
                    </div>
                    <div style="font-size:0.78em;
                    color:#888;margin-top:2px">
                        📍 {row["wilayah"]},
                        {row["provinsi"]}
                    </div>
                </div>
                <div style="text-align:right">
                    <div style="font-size:1.2em;
                    font-weight:700;
                    color:#0F6E56">
                        {int(row["avg_pg_est"])}
                    </div>
                    <div style="font-size:0.72em;
                    color:#888">PG Avg Est</div>
                </div>
            </div>
            <div style="display:flex;
            gap:16px;margin-top:8px;
            flex-wrap:wrap">
                <span style="font-size:0.78em;
                color:#666">
                    📚 {int(row["n_prodi"])} Prodi
                </span>
                <span style="font-size:0.78em;
                color:#666">
                    ⚔️ {row["avg_rasio"]:.1f}x
                </span>
                <span style="font-size:0.78em;
                color:#666">
                    🎓 Diterima: {min(float(row["acc_rate"] or 0), 100):.1f}%
                </span>
                <span style="font-size:0.78em;
                color:#0F6E56">
                    ★ Data SF: {int(
                        row["n_sf_reliable"]
                    )} prodi
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)