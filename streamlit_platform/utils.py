# LolosKampus Platform — utils.py
# Shared utilities, data loader, scoring engine

import os
import json
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import norm
import streamlit as st

# ══════════════════════════════════════════════════
# PATHS
# ══════════════════════════════════════════════════
BASE_DIR  = Path(__file__).parent.parent
DATA_DIR  = BASE_DIR / "data" / "app"
RPT_DIR   = BASE_DIR / "reports"

# ══════════════════════════════════════════════════
# DATA LOADER — cached for performance
# ══════════════════════════════════════════════════
@st.cache_resource
def load_config():
    with open(DATA_DIR / "app_config.json") as f:
        return json.load(f)

@st.cache_resource
def load_lookup():
    df = pd.read_parquet(DATA_DIR / "score_lookup.parquet")
    return df.set_index(["nilai_utbk","kode_prodi"])

@st.cache_resource
def load_app_data():
    df = pd.read_parquet(DATA_DIR / "loloskampus_app.parquet")
    cat_cols = df.select_dtypes("category").columns
    for col in cat_cols:
        df[col] = df[col].astype(str)
    return df

@st.cache_resource
def load_ptn_index():
    return pd.read_parquet(DATA_DIR / "ptn_index.parquet")

@st.cache_resource
def load_prodi_index():
    return pd.read_parquet(DATA_DIR / "prodi_index.parquet")

@st.cache_resource
def load_pg_ref():
    return pd.read_parquet(DATA_DIR / "passing_grade_ref.parquet")

@st.cache_resource
def load_ptn_list():
    with open(DATA_DIR / "ptn_list.json") as f:
        return json.load(f)

@st.cache_resource
def load_prodi_list():
    with open(DATA_DIR / "prodi_list.json") as f:
        return json.load(f)

@st.cache_resource
def load_search_index():
    with open(DATA_DIR / "ptn_search_index.json") as f:
        ptn = json.load(f)
    with open(DATA_DIR / "prodi_search_index.json") as f:
        prodi = json.load(f)
    return ptn, prodi

# ══════════════════════════════════════════════════
# CONSTANTS
# ══════════════════════════════════════════════════
CFG = load_config()

MEAN_2026    = CFG["MEAN_2026"]
STD_2026     = CFG["STD_2026"]
THRESHOLD_SA = CFG["THRESHOLD_SANGAT_AMAN"]
THRESHOLD_A  = CFG["THRESHOLD_AMAN"]
THRESHOLD_B  = CFG["THRESHOLD_BERJUANG"]

STATUS_CONFIG = {
    "SANGAT AMAN": {
        "emoji": "🟢", "color": "#0F6E56",
        "bg"   : "#E8F5F1",
        "label": "Sangat Aman",
        "desc" : "Peluang masuk sangat tinggi (≥75%)",
    },
    "AMAN": {
        "emoji": "✅", "color": "#1D9E75",
        "bg"   : "#F0FAF5",
        "label": "Aman",
        "desc" : "Peluang masuk tinggi (60–75%)",
    },
    "BERJUANG": {
        "emoji": "⚡", "color": "#BA7517",
        "bg"   : "#FEF9EC",
        "label": "Berjuang",
        "desc" : "Peluang masuk sedang (35–60%)",
    },
    "GAMBLING": {
        "emoji": "🎲", "color": "#D85A30",
        "bg"   : "#FEF0EB",
        "label": "Gambling",
        "desc" : "Peluang masuk rendah (<35%)",
    },
}

TIER_COLORS = {
    1: "#185FA5",
    2: "#378ADD",
    3: "#9EC8F5",
}

SUBTES_LABELS = CFG["SUBTES_LABELS"]
SUBTES_KEYS   = list(SUBTES_LABELS.keys())

CHOICE_ORDER_ADJ = {
    int(k): v for k, v
    in CFG["CHOICE_ORDER_ADJ"].items()
}
PORTFOLIO_ADJ    = CFG["PORTFOLIO_ADJ"]
SCHOOL_ADJ       = CFG["SCHOOL_ADJ"]
SUBTES_PROFILES  = CFG["SUBTES_WEIGHT_PROFILES"]

# ── Domain classification ─────────────────────────
DOMAIN_SAINTEK = [
    "saintek_kedokteran", "saintek_teknik",
    "saintek_sains", "saintek_pertanian",
]
DOMAIN_SOSHUM = [
    "soshum_hukum", "soshum_ekonomi",
    "soshum_sosial", "soshum_psikologi",
    "soshum_humaniora", "soshum_pendidikan",
]

DOMAIN_OPTIONS = {
    "Semua"  : "semua",
    "Saintek": "saintek",
    "Soshum" : "soshum",
}

def get_prodi_domain(
    weight_profile: str,
    nama_prodi: str = ""
) -> str:
    """Returns: saintek, soshum, or semua."""
    wp = str(weight_profile).strip()

    # Override: medical/health prodi
    # always saintek regardless of wp
    SAINTEK_KEYWORDS = [
        "dokter", "kedokteran", "farmasi",
        "keperawatan", "kebidanan",
        "kesehatan", "gizi", "fisioterapi",
        "radiologi", "analis kesehatan",
        "rekam medis", "optometri",
        "sanitasi", "epidemiologi",
        # Science education prodi
        "pendidikan ipa",
        "pendidikan fisika",
        "pendidikan kimia",
        "pendidikan biologi",
        "pendidikan matematika",
        "pendidikan ilmu pengetahuan alam",
        "tadris ipa", "tadris fisika",
        "tadris kimia", "tadris biologi",
        "tadris matematika",
        # Agriculture/fishery/forestry prodi
        "teknologi pangan",
        "teknologi hasil",
        "budidaya", "perikanan",
        "pembenihan", "peternakan",
        "kehutanan", "pertanian",
        "agribisnis", "agroteknologi",
        "agronomi", "hortikultura",
        "ilmu tanah", "ilmu kelautan",
        "manajemen sumberdaya",
        "teknik pertanian",
        "teknik lingkungan",
        "ilmu hama", "proteksi tanaman",
        "sosial ekonomi pertanian",
    ]
    SOSHUM_KEYWORDS = [
        "pendidikan ips",
        "pendidikan ilmu pengetahuan sosial",
        "pendidikan ekonomi",
        "pendidikan sejarah",
        "pendidikan geografi",
        "pendidikan sosiologi",
        "pendidikan pkn",
        "pendidikan pancasila",
        "pendidikan kewarganegaraan",
    ]
    nama_lower = str(nama_prodi).lower()
    # Check saintek keywords first
    if any(
        k in nama_lower
        for k in SAINTEK_KEYWORDS
    ):
        return "saintek"
    # Check soshum keywords
    if any(
        k in nama_lower
        for k in SOSHUM_KEYWORDS
    ):
        return "soshum"

    if wp in DOMAIN_SAINTEK:
        return "saintek"
    elif wp in DOMAIN_SOSHUM:
        return "soshum"
    return "semua"



JENJANG_OPTIONS = [
    "Semua",
    "Sarjana",
    "Sarjana Terapan",
    "Diploma Tiga",
]
WILAYAH_OPTIONS = [
    "Semua",
    "Jawa", "Sumatera", "Kalimantan",
    "Sulawesi", "Bali & NT",
    "Maluku", "Papua", "Lainnya",
]
TIER_OPTIONS = {
    "Semua Tier"      : [1, 2, 3],
    "Tier 1 — Elite"  : [1],
    "Tier 2 — Regional": [2],
    "Tier 3 — Lokal"  : [3],
}
SCHOOL_OPTIONS = [
    "A / Unggul",
    "B / Baik Sekali",
    "C / Baik",
    "Belum Akreditasi",
]
PORTFOLIO_OPTIONS = {
    "Tidak perlu portofolio": "none",
    "Kurang (1-2 bintang)"  : "poor",
    "Cukup (2-3 bintang)"   : "average",
    "Baik (3-4 bintang)"    : "good",
    "Sangat Baik (4-5 ★)"   : "excellent",
}

# ══════════════════════════════════════════════════
# SCORING ENGINE — Runtime
# ══════════════════════════════════════════════════
def round_nilai(nilai: float) -> int:
    """Round nilai to nearest 5 for lookup."""
    v = int(round(float(nilai) / 5) * 5)
    return max(400, min(820, v))

def nilai_to_percentile(nilai: float) -> dict:
    z   = (nilai - MEAN_2026) / STD_2026
    pct = norm.cdf(z) * 100
    top = 100 - pct
    n   = CFG["UTBK_2026"]["n_hadir"]

    if top <= 2:    kat = "🔥 Elite — Top 2%"
    elif top <= 5:  kat = "⭐ Sangat Tinggi — Top 5%"
    elif top <= 10: kat = "✅ Tinggi — Top 10%"
    elif top <= 20: kat = "📊 Di Atas Rata-rata"
    elif top <= 35: kat = "📉 Rata-rata"
    elif top <= 50: kat = "⚠️ Bawah Rata-rata"
    else:           kat = "❗ Rendah"

    return {
        "nilai"     : round(nilai, 1),
        "percentile": round(pct, 1),
        "top_pct"   : round(top, 2),
        "est_rank"  : int(n * top / 100),
        "kategori"  : kat,
        "lulus"     : nilai >= CFG["UTBK_2026"][
            "threshold_lulus"
        ],
    }

def compute_effective_nilai(
    subtes_scores : dict,
    weight_profile: str,
    base_nilai    : float,
) -> float:
    """Compute effective nilai from subtest scores."""
    if not subtes_scores:
        return base_nilai
    std_w   = SUBTES_PROFILES["default"]
    prodi_w = SUBTES_PROFILES.get(
        weight_profile, std_w
    )
    std_s = sum(
        subtes_scores.get(k, MEAN_2026) * v
        for k, v in std_w.items()
    )
    wgt_s = sum(
        subtes_scores.get(k, MEAN_2026) * v
        for k, v in prodi_w.items()
    )
    return round(0.60 * wgt_s + 0.40 * std_s, 1)

def get_user_multiplier(
    choice_order     : int  = 1,
    portfolio_quality: str  = "none",
    school_akreditasi: str  = "B / Baik Sekali",
    needs_portfolio  : bool = False,
) -> float:
    """Combined user-specific multiplier."""
    port = portfolio_quality if needs_portfolio            else "none"
    return (
        CHOICE_ORDER_ADJ.get(choice_order, 1.0)
        * PORTFOLIO_ADJ.get(port, 1.0)
        * SCHOOL_ADJ.get(school_akreditasi, 1.02)
    )


def realistic_prob(
    top_pct          : float,
    pct_needed       : float,
    tier             : int   = 2,
    peminat_trend    : str   = "Stable",
    choice_order     : int   = 1,
    school_akreditasi: str   = "B / Baik Sekali",
    nilai_siswa      : float = 0,
    pg_est           : float = 0,
) -> float:
    """
    Two-signal probability model.

    Signal 1: Rasio-based (competition level)
    Signal 2: PG-based (nilai vs passing grade)

    Final = 0.35 x rasio_signal
           + 0.65 x pg_signal

    Tier caps: T1=72%, T2=80%, T3=82%
    """
    top_pct_s  = max(top_pct, 0.01)
    pct_needed = max(pct_needed, 0.01)

    # Signal 1: Rasio-based
    gap_norm  = (top_pct_s - pct_needed) / pct_needed
    sig_rasio = 1 / (1 + np.exp(0.8 * gap_norm))

    # Signal 2: PG-based
    if pg_est > 0 and nilai_siswa > 0:
        pg_gap   = float(nilai_siswa) - float(pg_est)
        sig_pg   = 1 / (1 + np.exp(-0.055 * pg_gap))
        combined = 0.50 * sig_rasio + 0.50 * sig_pg
    else:
        combined = sig_rasio

    # Tier caps
    max_prob = {1:0.72,2:0.80,3:0.82}.get(tier,0.75)
    min_prob = {1:0.03,2:0.04,3:0.05}.get(tier,0.04)

    # Adjustments
    trend_adj = {
        "Rising" : -0.04,
        "Stable" :  0.00,
        "Falling": +0.04,
        "Unknown":  0.00,
    }.get(str(peminat_trend).strip(), 0)

    order_adj = {
        1: +0.02, 2:  0.00,
        3: -0.02, 4: -0.03,
    }.get(int(choice_order), 0)

    school_adj = {
        "A / Unggul"      : +0.02,
        "B / Baik Sekali" :  0.00,
        "C / Baik"        : -0.01,
        "Belum Akreditasi": -0.02,
    }.get(str(school_akreditasi), 0)

    final = (
        combined + trend_adj + order_adj + school_adj
    )
    final = max(min_prob, min(max_prob, final))
    return round(final * 100, 1)


def classify_score(
    score: float,
    prob : float = None
) -> tuple:
    """
    Classify using prob if available,
    else use match score thresholds.
    Returns (status, emoji, color, bg).
    """
    if prob is not None:
        # Prob-based classification
        if prob >= 75.0:   s = "SANGAT AMAN"
        elif prob >= 60.0: s = "AMAN"
        elif prob >= 35.0: s = "BERJUANG"
        else:              s = "GAMBLING"
    else:
        # Fallback to match score
        if score >= THRESHOLD_SA:   s = "SANGAT AMAN"
        elif score >= THRESHOLD_A:  s = "AMAN"
        elif score >= THRESHOLD_B:  s = "BERJUANG"
        else:                       s = "GAMBLING"
    cfg = STATUS_CONFIG[s]
    return s, cfg["emoji"], cfg["color"], cfg["bg"]

def score_to_prob(score: float) -> float:
    # Legacy function kept for compatibility
    # New code uses realistic_prob() directly
    p = 1 / (1 + np.exp(-2 * (score - 1)))
    return round(min(max(p, 0.02), 0.97) * 100, 1)

def check_gender(nama_prodi: str,
                 gender: str) -> dict:
    """Check gender eligibility."""
    p    = str(nama_prodi).lower()
    g    = str(gender).lower()
    only = CFG["PRODI_GENDER_RESTRICTION"][
        "perempuan_only"
    ]
    warn = CFG["PRODI_GENDER_RESTRICTION"][
        "perempuan_warn"
    ]
    if any(kw in p for kw in only):
        if g == "laki-laki":
            return {"eligible": False,
                    "warning" : True,
                    "reason"  : "Khusus perempuan"}
    if any(kw in p for kw in warn):
        if g == "laki-laki":
            return {"eligible": True,
                    "warning" : True,
                    "reason"  : "Umumnya perempuan"}
    return {"eligible": True,
            "warning" : False, "reason": ""}

def needs_portfolio(nama_prodi: str) -> bool:
    p = str(nama_prodi).lower()
    return any(kw in p
               for kw in CFG["PORTFOLIO_KEYWORDS"])

# ══════════════════════════════════════════════════
# MAIN RECOMMENDATION FUNCTION
# Fast lookup-based scoring
# ══════════════════════════════════════════════════
def get_recommendations(
    nilai_utbk        : float,
    subtes_scores     : dict  = None,
    choice_order      : int   = 1,
    school_akreditasi : str   = "B / Baik Sekali",
    portfolio_quality : str   = "none",
    gender            : str   = "laki-laki",
    filter_jenjang    : list  = None,
    filter_wilayah    : list  = None,
    filter_tier       : list  = None,
    filter_domain     : str   = "semua",
    min_peminat       : int   = 100,
    top_n             : int   = 30,
) -> dict:
    """
    Fast recommendation using pre-computed lookup.
    Returns dict with 4-tier split + strategy.
    """
    lookup   = load_lookup()
    df_app   = load_app_data()
    nilai_r  = round_nilai(nilai_utbk)

    # ── Get base scores from lookup ───────────────
    try:
        base_scores = lookup.loc[nilai_r][
            "base_score"
        ].values
        kode_prodis = lookup.loc[nilai_r].index
    except KeyError:
        nilai_r     = round_nilai(
            max(400, min(820, nilai_utbk))
        )
        base_scores = lookup.loc[nilai_r][
            "base_score"
        ].values
        kode_prodis = lookup.loc[nilai_r].index

    # ── Build results df ──────────────────────────
    df_res = df_app.copy()

    # Gender filter
    def gender_ok(row):
        return check_gender(
            row["nama_prodi"], gender
        )["eligible"]
    df_res = df_res[df_res.apply(gender_ok, axis=1)]

    # Min peminat filter
    df_res = df_res[
        df_res["peminat_2025"] >= min_peminat
    ]

    # User filters
    if filter_jenjang and "Semua" not in filter_jenjang:
        df_res = df_res[
            df_res["jenjang"].isin(filter_jenjang)
        ]
    if filter_wilayah and "Semua" not in filter_wilayah:
        df_res = df_res[
            df_res["wilayah"].isin(filter_wilayah)
        ]
    if filter_tier:
        df_res = df_res[
            df_res["tier"].isin(filter_tier)
        ]

    # ── Domain filter ────────────────────────
    if filter_domain and filter_domain != "semua":
        df_res = df_res[
            df_res.apply(
                lambda r: get_prodi_domain(
                    r["weight_profile"],
                    r.get("nama_prodi", "")
                ),
                axis=1
            ) == filter_domain
        ]

    if len(df_res) == 0:
        return {"error": "Tidak ada data ditemukan"}

    # ── Apply user multiplier per row ─────────────
    results = []
    for _, row in df_res.iterrows():
        kode  = row["kode_prodi"]
        wp    = row.get("weight_profile","default")
        np_   = row.get("needs_portfolio", False)

        # Subtest adjustment
        if subtes_scores:
            eff_nilai = compute_effective_nilai(
                subtes_scores, wp, nilai_utbk
            )
            eff_r = round_nilai(eff_nilai)
        else:
            eff_nilai = nilai_utbk
            eff_r     = nilai_r

        # Get base score
        try:
            base = float(
                lookup.loc[(eff_r, kode),
                           "base_score"]
            )
        except KeyError:
            base = float(
                lookup.loc[nilai_r][
                    "base_score"
                ].mean()
            )

        # User multiplier
        mult  = get_user_multiplier(
            choice_order      = choice_order,
            portfolio_quality = portfolio_quality,
            school_akreditasi = school_akreditasi,
            needs_portfolio   = bool(np_),
        )
        final = base * mult

        # Compute realistic probability
        _top_pct = nilai_to_percentile(
            eff_nilai
        )["top_pct"]
        _rasio_eff = float(
            row.get("rasio_5yr_avg")
            or row.get("rasio_keketatan")
            or 5
        )
        _pct_needed = (
            1 / max(_rasio_eff, 1)
        ) * 100
        _trend = str(
            row.get("peminat_trend","Stable")
        )
        _pg_est = float(
            row.get("passing_grade_est", 0)
            or 0
        )
        prob = realistic_prob(
            top_pct           = _top_pct,
            pct_needed        = _pct_needed,
            tier              = int(
                row.get("tier", 2)
            ),
            peminat_trend     = _trend,
            choice_order      = choice_order,
            school_akreditasi = school_akreditasi,
            nilai_siswa       = float(nilai_utbk),
            pg_est            = _pg_est,
        )
        status, emoji, color, bg = classify_score(
            final, prob
        )

        # ── Prestige-Aware Relevance Score ───
        # For high scorers: prioritize
        # prestigious/competitive programs
        # For low scorers: prioritize
        # achievable programs
        top_pct = nilai_to_percentile(
            eff_nilai
        )["top_pct"]
        rasio   = float(
            row.get("rasio_5yr_avg")
            or row.get("rasio_keketatan")
            or 5
        )
        pct_needed = (1 / max(rasio, 1)) * 100
        ratio_fit  = pct_needed / max(top_pct, 0.1)

        # Prestige factor: reward high-rasio
        # programs for high-scoring students
        # top_pct <= 5 = elite student
        if top_pct <= 2:
            # Elite: reward very competitive
            # programs (high rasio)
            prestige_w = 0.70
            fit_w      = 0.30
        elif top_pct <= 5:
            prestige_w = 0.55
            fit_w      = 0.45
        elif top_pct <= 10:
            prestige_w = 0.40
            fit_w      = 0.60
        elif top_pct <= 20:
            prestige_w = 0.25
            fit_w      = 0.75
        else:
            # Average/below: focus on fit
            prestige_w = 0.10
            fit_w      = 0.90

        # Fit score: how well matched
        if 0.3 <= ratio_fit <= 2.0:
            fit = 1.0 - abs(
                np.log(ratio_fit)
            ) * 0.4
        else:
            fit = max(
                0.05,
                1.0 - abs(
                    np.log(ratio_fit)
                ) * 0.8
            )
        fit = min(1.0, fit)

        # Prestige score: normalized rasio
        # Max rasio in data ~200x
        # Normalize to 0-1
        prestige = min(
            1.0, np.log1p(rasio) / np.log1p(200)
        )

        # Combined relevance
        rel_base = (
            fit_w * fit
            + prestige_w * prestige
        )

        # Tier bonus
        tier_bonus = {
            1: 0.35, 2: 0.15, 3: 0.0
        }.get(int(row["tier"]), 0)

        # SF data bonus
        sf_n = row.get("sf_n_samples", 0)
        sf_bonus = (
            0.05
            if pd.notna(sf_n)
            and float(sf_n or 0) >= 3
            else 0
        )

        # Subtest bonus: if effective nilai
        # is higher than base nilai for
        # this program's profile
        _score_diff = (
            float(eff_nilai) - float(nilai_utbk)
            if subtes_scores else 0.0
        )
        subtest_bonus = (
            0.05
            if subtes_scores
            and _score_diff > 5
            else 0
        )

        rel = (
            rel_base
            + tier_bonus
            + sf_bonus
            + subtest_bonus
        )

        results.append({
            "kode_prodi"      : kode,
            "ptn_id"          : row["ptn_id"],
            "nama_ptn"        : row["nama_ptn"],
            "nama_prodi"      : row["nama_prodi"],
            "jenjang"         : row["jenjang"],
            "wilayah"         : row["wilayah"],
            "provinsi"        : row["provinsi"],
            "tier"            : int(row["tier"]),
            "tier_label"      : row["tier_label"],
            "daya_tampung_2026": row["daya_tampung_2026"],
            "peminat_2025"    : row["peminat_2025"],
            "rasio_keketatan" : row["rasio_keketatan"],
            "rasio_5yr_avg"   : rasio,
            "peminat_trend"   : row["peminat_trend"],
            "passing_grade_est": row.get(
                "passing_grade_est"
            ),
            "sf_n_samples"    : row.get("sf_n_samples"),
            "needs_portfolio" : bool(np_),
            "weight_profile"  : wp,
            "gender_warn"     : check_gender(
                row["nama_prodi"], gender
            )["warning"],
            "base_score"      : round(base, 3),
            "final_score"     : round(final, 3),
            "status"          : status,
            "emoji"           : emoji,
            "color"           : color,
            "bg"              : bg,
            "probability"     : prob,
            "effective_nilai" : eff_nilai,
            "rel_score"       : rel,
        })

    df_all = pd.DataFrame(results)

    # ── Split into 4 tiers ────────────────────────
    def get_tier(status, n=top_n):
        # Pool size = max(top_n, 50) to ensure
        # enough candidates for scaling
        pool_size = max(n, top_n, 50)
        return (
            df_all[df_all["status"]==status]
            .sort_values("rel_score",
                         ascending=False)
            .head(pool_size)
            .reset_index(drop=True)
        )

    sangat_aman = get_tier("SANGAT AMAN")
    aman        = get_tier("AMAN")
    berjuang    = get_tier("BERJUANG")
    gambling    = get_tier("GAMBLING")

    # Apply domain filter to all pools
    if filter_domain and filter_domain != "semua":
        def domain_mask(df):
            if len(df) == 0:
                return df
            return df[
                df.apply(
                    lambda r: get_prodi_domain(
                        r["weight_profile"],
                        r.get("nama_prodi","")
                    ) == filter_domain,
                    axis=1
                )
            ].reset_index(drop=True)
        sangat_aman = domain_mask(sangat_aman)
        aman        = domain_mask(aman)
        berjuang    = domain_mask(berjuang)
        gambling    = domain_mask(gambling)

    # ── Select 10 recommendations ─────────────────
    top_pct = nilai_to_percentile(
        nilai_utbk
    )["top_pct"]

    if top_pct <= 5:
        target = {"SANGAT AMAN":2,"AMAN":3,
                  "BERJUANG":3,"GAMBLING":2}
    elif top_pct <= 10:
        target = {"SANGAT AMAN":2,"AMAN":4,
                  "BERJUANG":3,"GAMBLING":1}
    elif top_pct <= 20:
        target = {"SANGAT AMAN":3,"AMAN":3,
                  "BERJUANG":3,"GAMBLING":1}
    elif top_pct <= 35:
        target = {"SANGAT AMAN":3,"AMAN":4,
                  "BERJUANG":2,"GAMBLING":1}
    elif top_pct <= 50:
        target = {"SANGAT AMAN":4,"AMAN":3,
                  "BERJUANG":2,"GAMBLING":1}
    else:
        target = {"SANGAT AMAN":5,"AMAN":3,
                  "BERJUANG":1,"GAMBLING":1}

    pools = {
        "SANGAT AMAN": sangat_aman,
        "AMAN"       : aman,
        "BERJUANG"   : berjuang,
    }

    # Scale target to top_n
    # Base is 10, scale proportionally
    scale = max(1, top_n / 10)

    # Remove GAMBLING, redistribute to BERJUANG
    target_no_gambling = {
        k: v for k, v in target.items()
        if k != "GAMBLING"
    }
    if "GAMBLING" in target:
        extra = target["GAMBLING"]
        target_no_gambling["BERJUANG"] = (
            target_no_gambling.get(
                "BERJUANG", 0
            ) + extra
        )

    # Scale each tier slot proportionally
    target_scaled = {
        k: max(1, int(round(v * scale)))
        for k, v in target_no_gambling.items()
    }
    target = target_scaled

    top10     = []
    used_keys = set()

    for tier_name, n_target in target.items():
        pool  = pools[tier_name]
        count = 0
        for _, row in pool.iterrows():
            if count >= n_target:
                break
            key = (row["nama_ptn"],
                   row["nama_prodi"])
            if key in used_keys:
                continue
            top10.append({
                "tier_badge": tier_name,
                **row.to_dict(),
            })
            used_keys.add(key)
            count += 1

    # Fill remaining slots if < top_n
    if len(top10) < top_n:
        for tier_name in [
            "SANGAT AMAN", "AMAN", "BERJUANG"
        ]:
            if tier_name not in pools:
                continue
            for _, row in (
                pools[tier_name].iterrows()
            ):
                if len(top10) >= top_n:
                    break
                key = (row["nama_ptn"],
                       row["nama_prodi"])
                if key in used_keys:
                    continue
                top10.append({
                    "tier_badge": tier_name,
                    **row.to_dict(),
                })
                used_keys.add(key)

    # Renumber
    for i, r in enumerate(top10):
        r["rank"] = i + 1

    # ── Build 4-choice strategy ───────────────────
    strategy  = []
    strat_keys = set()

    def pick(pool, exclude, need_vokasi=False):
        for _, r in pool.iterrows():
            key = (r["nama_ptn"], r["nama_prodi"])
            if key in exclude:
                continue
            if need_vokasi:
                j = str(r["jenjang"])
                if j not in ["Sarjana Terapan",
                              "Diploma Tiga",
                              "Diploma Empat","D4",
                              "D3"]:
                    continue
            return r
        return None

    # ── Strategy Logic ───────────────────────
    # SNBT Strategy:
    # P1: SANGAT AMAN/AMAN Tier 1-2 prestisius
    #     (impian realistis, bergengsi)
    # P2: SANGAT AMAN/AMAN Tier 1-2 berbeda
    #     (impian realistis kedua)
    # P3: SANGAT AMAN Tier 2-3 prob tinggi
    #     (pengaman, dijamin lolos)
    # P4: SANGAT AMAN Tier 3 prob tertinggi
    #     (backup aman, universitas lokal)

    # Pool: SANGAT AMAN + AMAN only
    # Sorted by prestige (Tier 1 first,
    # then high rasio = competitive)
    def prestige_sort(df):
        if len(df) == 0:
            return df
        # Sort by:
        # 1. Tier ASC (Tier 1 first)
        # 2. PG est DESC (higher PG = harder
        #    = more prestigious = P1)
        # 3. Rasio DESC as tiebreaker
        df = df.copy()
        df["pg_fill"] = (
            pd.to_numeric(
                df.get("passing_grade_est",
                       pd.Series([600]*len(df))),
                errors="coerce"
            ).fillna(600)
        )
        return df.sort_values(
            ["tier", "pg_fill",
             "rasio_keketatan"],
            ascending=[True, False, False]
        ).drop(
            columns=["pg_fill"]
        ).reset_index(drop=True)

    # Combine SA + AMAN, sorted by prestige
    safe_pool = pd.concat(
        [sangat_aman, aman],
        ignore_index=True
    )

    # Filter by PG — only recommend prodi
    # where PG is within reach of nilai siswa
    # PG margin: allow up to 30 pts above nilai
    # (model uncertainty buffer)
    _nilai = float(nilai_utbk)
    _pg_margin = 30.0
    def pg_reachable(df, margin=_pg_margin):
        if len(df) == 0:
            return df
        _pg = pd.to_numeric(
            df["passing_grade_est"],
            errors="coerce"
        ).fillna(0)
        # Include if PG=0 (no data) or
        # PG <= nilai + margin
        mask = (_pg == 0) | (_pg <= _nilai + margin)
        return df[mask].reset_index(drop=True)

    safe_pool     = pg_reachable(safe_pool)
    safe_prestige = prestige_sort(safe_pool)

    # Backup pool: Tier 2-3 highest prob
    # Already filtered by pg_reachable
    backup_pool = safe_pool[
        safe_pool["tier"].isin([2, 3])
    ].sort_values(
        "probability", ascending=False
    ).reset_index(drop=True)

    # Tier 3 only for P4
    tier3_pool = safe_pool[
        safe_pool["tier"] == 3
    ].sort_values(
        "probability", ascending=False
    ).reset_index(drop=True)

    # Also filter sa_by_prob and aman_by_prob
    sa_filtered   = pg_reachable(sangat_aman)
    aman_filtered = pg_reachable(aman)
    sa_by_prob = sa_filtered.sort_values(
        "probability", ascending=False
    ).reset_index(drop=True)
    aman_by_prob = aman_filtered.sort_values(
        "probability", ascending=False
    ).reset_index(drop=True)

    # Slot 1: Prestigious SANGAT AMAN/AMAN
    r = pick(safe_prestige, strat_keys)
    if r is None:
        r = pick(berjuang, strat_keys)
    if r is not None:
        strategy.append({
            "slot"       : 1,
            "label"      : "PILIHAN UTAMA",
            "nama_ptn"   : r["nama_ptn"],
            "nama_prodi" : r["nama_prodi"],
            "jenjang"    : r["jenjang"],
            "tier_label" : r["tier_label"],
            "probability"       : r["probability"],
            "status"            : r["status"],
            "emoji"             : r["emoji"],
            "passing_grade_est" : r.get(
                "passing_grade_est", 0
            ),
        })
        strat_keys.add(
            (r["nama_ptn"], r["nama_prodi"])
        )

    # Slot 2: Second prestigious choice
    r = pick(safe_prestige, strat_keys)
    if r is None:
        r = pick(backup_pool, strat_keys)
    if r is not None:
        strategy.append({
            "slot"       : 2,
            "label"      : "PILIHAN UTAMA",
            "nama_ptn"   : r["nama_ptn"],
            "nama_prodi" : r["nama_prodi"],
            "jenjang"    : r["jenjang"],
            "tier_label" : r["tier_label"],
            "probability"       : r["probability"],
            "status"            : r["status"],
            "emoji"             : r["emoji"],
            "passing_grade_est" : r.get(
                "passing_grade_est", 0
            ),
        })
        strat_keys.add(
            (r["nama_ptn"], r["nama_prodi"])
        )

    # Slot 3: Safety — Tier 2-3 high prob
    r = pick(backup_pool, strat_keys)
    if r is None:
        r = pick(safe_prestige, strat_keys)
    if r is not None:
        strategy.append({
            "slot"       : 3,
            "label"      : "PENGAMAN 🛡️",
            "nama_ptn"   : r["nama_ptn"],
            "nama_prodi" : r["nama_prodi"],
            "jenjang"    : r["jenjang"],
            "tier_label" : r["tier_label"],
            "probability"       : r["probability"],
            "status"            : r["status"],
            "emoji"             : r["emoji"],
            "passing_grade_est" : r.get(
                "passing_grade_est", 0
            ),
        })
        strat_keys.add(
            (r["nama_ptn"], r["nama_prodi"])
        )

    # Slot 4: Challenge/Dream choice
    # Count akademik in current strategy
    n_akad = sum(
        1 for s in strategy
        if str(s["jenjang"]) == "Sarjana"
    )
    n_vok  = sum(
        1 for s in strategy
        if str(s["jenjang"]) in [
            "Sarjana Terapan","Diploma Tiga",
            "Diploma Empat","D4","D3"
        ]
    )
    # If less than 4 slots filled, ensure slot 4
    # always has something


    if n_akad >= 2 and n_vok == 0:
        # Must add vokasi for SNBT compliance
        # VOKASI: pick from SA/AMAN vokasi
        vok_safe = safe_pool[
            safe_pool["jenjang"].isin([
                "Sarjana Terapan",
                "Diploma Tiga",
                "Diploma Empat","D4","D3"
            ])
        ].sort_values(
            "probability", ascending=False
        )
        r = pick(vok_safe, strat_keys)
        if r is None:
            # Fallback: any vokasi
            all_vok = df_all[
                df_all["jenjang"].isin([
                    "Sarjana Terapan",
                    "Diploma Tiga",
                    "Diploma Empat","D4","D3"
                ])
            ].sort_values(
                "probability", ascending=False
            )
            r = pick(all_vok, strat_keys)
        label = "VOKASI (SNBT)"
    else:
        # Slot 4: Backup/Pengaman
        # Always from SA/AMAN pool
        # Priority: Tier3 → Tier2 → Tier1
        # highest prob (not used yet)
        r = pick(tier3_pool, strat_keys)
        if r is None:
            r = pick(backup_pool, strat_keys)
        if r is None:
            r = pick(sa_by_prob, strat_keys)
        if r is None:
            r = pick(safe_prestige, strat_keys)
        label = "PENGAMAN 🛡️"

    if r is not None:
        strategy.append({
            "slot"       : 4,
            "label"      : label,
            "nama_ptn"   : r["nama_ptn"],
            "nama_prodi" : r["nama_prodi"],
            "jenjang"    : r["jenjang"],
            "tier_label" : r["tier_label"],
            "probability"       : r["probability"],
            "status"            : r["status"],
            "emoji"             : r["emoji"],
            "passing_grade_est" : r.get(
                "passing_grade_est", 0
            ),
        })

    return {
        "nilai_utbk"   : nilai_utbk,
        "percentile"   : nilai_to_percentile(
            nilai_utbk
        ),
        "sangat_aman"  : sangat_aman,
        "aman"         : aman,
        "berjuang"     : berjuang,
        "gambling"     : gambling,
        "top10"        : top10,
        "strategy"     : strategy,
        "n_sangat_aman": len(sangat_aman),
        "n_aman"       : len(aman),
        "n_berjuang"   : len(berjuang),
        "n_gambling"   : len(gambling),
    }

# ══════════════════════════════════════════════════
# MODE 2: By PTN
# ══════════════════════════════════════════════════
def get_prodi_by_ptn(
    nilai_utbk       : float,
    ptn_id           : int,
    subtes_scores    : dict = None,
    choice_order     : int  = 1,
    school_akreditasi: str  = "B / Baik Sekali",
    portfolio_quality: str  = "none",
    gender           : str  = "laki-laki",
) -> pd.DataFrame:
    """Mode 2: Get all prodi at a PTN with probs."""
    lookup = load_lookup()
    df_app = load_app_data()
    nilai_r = round_nilai(nilai_utbk)

    df_ptn = df_app[
        df_app["ptn_id"] == ptn_id
    ].copy()

    if len(df_ptn) == 0:
        return pd.DataFrame()

    results = []
    for _, row in df_ptn.iterrows():
        kode = row["kode_prodi"]
        wp   = row.get("weight_profile","default")
        np_  = row.get("needs_portfolio", False)

        g_check = check_gender(
            row["nama_prodi"], gender
        )

        if subtes_scores:
            eff_nilai = compute_effective_nilai(
                subtes_scores, wp, nilai_utbk
            )
            eff_r = round_nilai(eff_nilai)
        else:
            eff_nilai = nilai_utbk
            eff_r     = nilai_r

        try:
            base = float(
                lookup.loc[(eff_r, kode),
                           "base_score"]
            )
        except KeyError:
            continue

        mult  = get_user_multiplier(
            choice_order, portfolio_quality,
            school_akreditasi, bool(np_)
        )
        final = base * mult
        status, emoji, color, bg = classify_score(
            final
        )
        prob  = score_to_prob(final)

        results.append({
            "nama_prodi"      : row["nama_prodi"],
            "jenjang"         : row["jenjang"],
            "daya_tampung_2026": row["daya_tampung_2026"],
            "peminat_2025"    : row["peminat_2025"],
            "rasio_keketatan" : row["rasio_keketatan"],
            "peminat_trend"   : row["peminat_trend"],
            "passing_grade_est": row.get(
                "passing_grade_est"
            ),
            "sf_n_samples"    : row.get("sf_n_samples"),
            "needs_portfolio" : bool(np_),
            "gender_eligible" : g_check["eligible"],
            "gender_warn"     : g_check["warning"],
            "final_score"     : round(final, 3),
            "status"          : status,
            "emoji"           : emoji,
            "color"           : color,
            "bg"              : bg,
            "probability"     : prob,
        })

    df_out = pd.DataFrame(results)
    if len(df_out) > 0:
        df_out = df_out.sort_values(
            "probability", ascending=False
        ).reset_index(drop=True)
        df_out.index = df_out.index + 1
    return df_out

# ══════════════════════════════════════════════════
# MODE 3: By Prodi
# ══════════════════════════════════════════════════
def get_ptn_by_prodi(
    nilai_utbk       : float,
    nama_prodi       : str,
    subtes_scores    : dict = None,
    choice_order     : int  = 1,
    school_akreditasi: str  = "B / Baik Sekali",
    portfolio_quality: str  = "none",
    gender           : str  = "laki-laki",
) -> pd.DataFrame:
    """Mode 3: Get all PTN offering a prodi."""
    lookup = load_lookup()
    df_app = load_app_data()
    nilai_r = round_nilai(nilai_utbk)

    df_pr = df_app[
        df_app["nama_prodi"].str.lower()
        == nama_prodi.lower()
    ].copy()

    if len(df_pr) == 0:
        return pd.DataFrame()

    results = []
    for _, row in df_pr.iterrows():
        kode = row["kode_prodi"]
        wp   = row.get("weight_profile","default")
        np_  = row.get("needs_portfolio", False)

        if subtes_scores:
            eff_nilai = compute_effective_nilai(
                subtes_scores, wp, nilai_utbk
            )
            eff_r = round_nilai(eff_nilai)
        else:
            eff_nilai = nilai_utbk
            eff_r     = nilai_r

        try:
            base = float(
                lookup.loc[(eff_r, kode),
                           "base_score"]
            )
        except KeyError:
            continue

        mult  = get_user_multiplier(
            choice_order, portfolio_quality,
            school_akreditasi, bool(np_)
        )
        final = base * mult
        status, emoji, color, bg = classify_score(
            final
        )
        prob  = score_to_prob(final)

        results.append({
            "nama_ptn"        : row["nama_ptn"],
            "tier_label"      : row["tier_label"],
            "tier"            : int(row["tier"]),
            "wilayah"         : row["wilayah"],
            "provinsi"        : row["provinsi"],
            "daya_tampung_2026": row["daya_tampung_2026"],
            "peminat_2025"    : row["peminat_2025"],
            "rasio_keketatan" : row["rasio_keketatan"],
            "peminat_trend"   : row["peminat_trend"],
            "passing_grade_est": row.get(
                "passing_grade_est"
            ),
            "sf_n_samples"    : row.get("sf_n_samples"),
            "final_score"     : round(final, 3),
            "status"          : status,
            "emoji"           : emoji,
            "color"           : color,
            "bg"              : bg,
            "probability"     : prob,
        })

    df_out = pd.DataFrame(results)
    if len(df_out) > 0:
        df_out = df_out.sort_values(
            "probability", ascending=False
        ).reset_index(drop=True)
        df_out.index = df_out.index + 1
    return df_out

# ══════════════════════════════════════════════════
# UI HELPERS
# ══════════════════════════════════════════════════
def format_number(n: float, decimals: int = 0) -> str:
    if pd.isna(n):
        return "—"
    if decimals == 0:
        return f"{int(n):,}"
    return f"{n:,.{decimals}f}"

def badge_html(status: str,
               prob  : float = None) -> str:
    cfg   = STATUS_CONFIG.get(status, {})
    emoji = cfg.get("emoji","?")
    color = cfg.get("color","#888")
    bg    = cfg.get("bg","#f5f5f5")
    prob_str = f" {prob:.0f}%" if prob else ""
    return (
        f'<span style="background:{bg}; color:{color}; '
        f'border:1px solid {color}; border-radius:4px; '
        f'padding:2px 8px; font-size:0.85em; '
        f'font-weight:600;">' 
        f'{emoji} {status}{prob_str}</span>'
    )

def tier_badge_html(tier: int) -> str:
    labels = {
        1: ("Tier 1 — Elite",   "#185FA5","#EBF2FB"),
        2: ("Tier 2 — Regional","#378ADD","#F0F7FD"),
        3: ("Tier 3 — Lokal",   "#888780","#F5F5F0"),
    }
    label, color, bg = labels.get(
        tier, ("?","#888","#f5f5f5")
    )
    return (
        f'<span style="background:{bg}; color:{color}; '
        f'border:1px solid {color}; border-radius:4px; '
        f'padding:2px 8px; font-size:0.8em; '
        f'font-weight:600;">{label}</span>'
    )

def trend_badge_html(trend: str) -> str:
    cfg = {
        "Rising" : ("📈 Naik",  "#0F6E56","#E8F5F1"),
        "Falling": ("📉 Turun", "#993C1D","#FEF0EB"),
        "Stable" : ("➡️ Stabil","#444441","#F5F5F0"),
    }
    label, color, bg = cfg.get(
        trend, ("❓","#888","#f5f5f5")
    )
    return (
        f'<span style="background:{bg}; color:{color}; '
        f'border-radius:4px; padding:2px 8px; '
        f'font-size:0.8em;">{label}</span>'
    )