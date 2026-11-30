"""
SCBD — Smart Criteria-Based Decision System
Housing Feasibility Intelligence Platform · Fuzzy Tsukamoto Method
Enterprise Luxury UI · Built for Production Deployment
"""
import base64
import copy
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from fuzzy_core import (
    PRESETS,
    Variabel,
    buat_rules_otomatis,
    kategori_dinamis,
    tsukamoto,
)

# -----------------------------------------------------------------------------
# ASSET RESOLVER (LOGO SCBD)
# -----------------------------------------------------------------------------
FILE_DIR = Path(__file__).resolve().parent
LOGO_LOCATIONS = [
    FILE_DIR / "assets" / "logo.jpg",
    FILE_DIR.parent / "assets" / "logo.jpg",
]

LOGO_B64 = None
LOGO_PATH_STR = None
for loc in LOGO_LOCATIONS:
    if loc.exists():
        try:
            with open(loc, "rb") as f:
                LOGO_B64 = base64.b64encode(f.read()).decode("utf-8")
            LOGO_PATH_STR = str(loc)
            break
        except Exception:
            pass

# -----------------------------------------------------------------------------
# APPLICATION CONFIGURATION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="SCBD App — Housing Feasibility Intelligence",
    page_icon=LOGO_PATH_STR if LOGO_PATH_STR else "https://img.icons8.com/ios-filled/50/ffffff/apartment.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------------
# ENTERPRISE DESIGN SYSTEM (LUXURY TECH SAAS THEME)
# -----------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --bg-primary: #07090e;
    --bg-card: #0f1420;
    --bg-card-hover: #141c2c;
    --border-subtle: rgba(255, 255, 255, 0.08);
    --border-focus: rgba(56, 189, 248, 0.35);
    --text-primary: #f8fafc;
    --text-secondary: #94a3b8;
    --text-muted: #64748b;
    --accent-blue: #0284c7;
    --accent-cyan: #38bdf8;
    --accent-emerald: #10b981;
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: var(--bg-primary);
    color: var(--text-primary);
}

#MainMenu, footer, header { visibility: hidden; }

.block-container {
    padding-top: 1.25rem !important;
    padding-bottom: 3.5rem !important;
    max-width: 1380px;
}

/* TOP HEADER / APP BAR */
.enterprise-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.9rem 1.4rem;
    background: rgba(15, 20, 32, 0.7);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    margin-bottom: 1.5rem;
    backdrop-filter: blur(12px);
}
.header-brand-wrap {
    display: flex;
    align-items: center;
    gap: 0.9rem;
}
.header-logo-frame {
    width: 44px;
    height: 44px;
    border-radius: 10px;
    overflow: hidden;
    background: #000;
    border: 1px solid rgba(255, 255, 255, 0.15);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.4);
}
.header-logo-frame img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}
.brand-text-h1 {
    font-size: 1.25rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: #ffffff;
    margin: 0;
    line-height: 1.1;
}
.brand-text-sub {
    font-size: 0.75rem;
    color: var(--text-muted);
    font-weight: 500;
    margin: 0;
    letter-spacing: 0.02em;
}
.sys-status-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.35rem 0.85rem;
    background: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(16, 185, 129, 0.25);
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    color: #34d399;
    text-transform: uppercase;
}
.pulse-indicator {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 8px #10b981;
}

/* EXECUTIVE HERO CARDS */
.executive-hero {
    background: linear-gradient(135deg, rgba(15, 23, 42, 0.9) 0%, rgba(15, 20, 32, 0.95) 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    padding: 1.8rem 2rem;
    margin-bottom: 1.5rem;
    position: relative;
    box-shadow: 0 16px 36px -12px rgba(0, 0, 0, 0.5);
}
.hero-tagline {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--accent-cyan);
    margin-bottom: 0.4rem;
}
.hero-case-title {
    font-size: 1.75rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.025em;
    margin: 0 0 0.4rem 0;
}
.hero-case-desc {
    font-size: 0.92rem;
    color: var(--text-secondary);
    line-height: 1.55;
    margin: 0 0 1.5rem 0;
    max-width: 820px;
}
.metrics-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
    gap: 0.85rem;
}
.metric-tile {
    background: rgba(255, 255, 255, 0.025);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 12px;
    padding: 0.85rem 1rem;
    transition: border-color 0.2s ease;
}
.metric-tile:hover {
    border-color: rgba(255, 255, 255, 0.15);
}
.metric-tile-lbl {
    font-size: 0.68rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-muted);
    margin-bottom: 0.25rem;
}
.metric-tile-val {
    font-size: 1.45rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.02em;
    line-height: 1;
}

/* RECOMMENDATION SPOTLIGHT CONTAINER */
.spotlight-card {
    background: linear-gradient(135deg, rgba(2, 132, 199, 0.08) 0%, rgba(15, 23, 42, 0.6) 100%);
    border: 1px solid rgba(56, 189, 248, 0.25);
    border-radius: 16px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1.5rem;
    flex-wrap: wrap;
    box-shadow: 0 8px 24px -8px rgba(2, 132, 199, 0.2);
}
.spotlight-eyebrow {
    font-size: 0.7rem;
    font-weight: 700;
    color: var(--accent-cyan);
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 0.2rem;
}
.spotlight-prop-name {
    font-size: 1.55rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.02em;
    margin: 0;
}
.spotlight-score-box {
    text-align: right;
}
.spotlight-score-num {
    font-size: 2.5rem;
    font-weight: 900;
    color: #38bdf8;
    line-height: 1;
    letter-spacing: -0.03em;
}
.spotlight-score-lbl {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--text-muted);
    letter-spacing: 0.04em;
    margin-top: 0.2rem;
    text-transform: uppercase;
}

/* ELEGANT STATUS PILLS */
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.26rem 0.75rem;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.02em;
}
.pill-emerald {
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    color: #34d399;
}
.pill-blue {
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.3);
    color: #38bdf8;
}
.pill-amber {
    background: rgba(245, 158, 11, 0.12);
    border: 1px solid rgba(245, 158, 11, 0.3);
    color: #fbbf24;
}
.pill-rose {
    background: rgba(244, 63, 94, 0.12);
    border: 1px solid rgba(244, 63, 94, 0.3);
    color: #fb7185;
}

/* SECTION ANCHOR TITLE */
.enterprise-section-title {
    font-size: 1.05rem;
    font-weight: 700;
    letter-spacing: -0.015em;
    color: #ffffff;
    margin: 1.6rem 0 0.35rem 0;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.enterprise-section-sub {
    font-size: 0.82rem;
    color: var(--text-muted);
    margin: 0 0 1rem 0;
    line-height: 1.5;
}

/* WORKFLOW STAGE CALLOUT */
.workflow-stage-bar {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.75rem 1rem;
    background: rgba(255, 255, 255, 0.025);
    border-left: 3px solid var(--accent-cyan);
    border-radius: 0 8px 8px 0;
    margin: 1.25rem 0 0.85rem 0;
}
.stage-counter {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--accent-cyan);
    background: rgba(56, 189, 248, 0.1);
    padding: 0.2rem 0.5rem;
    border-radius: 4px;
}
.stage-title {
    font-size: 0.9rem;
    font-weight: 700;
    color: #ffffff;
}

/* SIDEBAR RESTYLING */
section[data-testid="stSidebar"] {
    background-color: #080a10 !important;
    border-right: 1px solid var(--border-subtle) !important;
}
section[data-testid="stSidebar"] .stButton button {
    background: linear-gradient(135deg, #0284c7 0%, #2563eb 100%) !important;
    color: #ffffff !important;
    border: none !important;
    font-weight: 600 !important;
    letter-spacing: 0.01em !important;
    border-radius: 8px !important;
    padding: 0.5rem 1rem !important;
    box-shadow: 0 4px 14px rgba(2, 132, 199, 0.25) !important;
}
section[data-testid="stSidebar"] .stDownloadButton button {
    background: rgba(255, 255, 255, 0.04) !important;
    border: 1px solid var(--border-subtle) !important;
    color: #cbd5e1 !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

/* TABS OVERRIDE */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.4rem;
    border-bottom: 1px solid var(--border-subtle) !important;
}
.stTabs [data-baseweb="tab"] {
    padding: 0.65rem 1.15rem !important;
    font-size: 0.84rem !important;
    font-weight: 600 !important;
    color: var(--text-muted) !important;
    border-bottom: 2px solid transparent !important;
}
.stTabs [aria-selected="true"] {
    color: #ffffff !important;
    border-bottom-color: var(--accent-cyan) !important;
    background: rgba(255, 255, 255, 0.02) !important;
}

/* CODE & MATH DISPLAY */
code, .stCode {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.85em !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# CONSTANTS & CATEGORY ATTRIBUTES
# -----------------------------------------------------------------------------
CATEGORY_METRICS = {
    "Sangat Layak": {"color": "#10b981", "pill_class": "pill-emerald", "label": "Highly Recommended"},
    "Layak": {"color": "#38bdf8", "pill_class": "pill-blue", "label": "Qualified"},
    "Kurang Layak": {"color": "#f59e0b", "pill_class": "pill-amber", "label": "Sub-optimal"},
    "Tidak Layak": {"color": "#f43f5e", "pill_class": "pill-rose", "label": "Disqualified"},
}

TEMPLATE_EMPTY = {
    "judul": "Analisis Kelayakan Hunian — Studi Kasus Kustom",
    "deskripsi": "Model analisis multi-kriteria untuk mengevaluasi kelayakan berbagai alternatif tempat tinggal.",
    "inputs": [
        Variabel("Aksesibilitas / Jarak", "km", 0.0, 10.0, ("DEKAT", "JAUH"), "menurun"),
        Variabel("Biaya Sewa", "juta/bln", 1.0, 15.0, ("MURAH", "MAHAL"), "menurun"),
        Variabel("Fasilitas & Layanan", "skor 0-100", 0.0, 100.0, ("MINIMAL", "LENGKAP"), "menaik"),
    ],
    "output": Variabel("Indeks Kelayakan", "skor 0-100", 0.0, 100.0, ("RENDAH", "TINGGI"), "menaik"),
    "objek": [
        {"Kode": "OB-01", "Nama Objek": "Unit Apartemen A", "Aksesibilitas / Jarak": 2.5, "Biaya Sewa": 4.5, "Fasilitas & Layanan": 80.0},
        {"Kode": "OB-02", "Nama Objek": "Unit Apartemen B", "Aksesibilitas / Jarak": 6.0, "Biaya Sewa": 2.8, "Fasilitas & Layanan": 60.0},
    ],
}
CATALOG_TEMPLATES = {"Custom Scenario (Blank Canvas)": TEMPLATE_EMPTY, **PRESETS}


# -----------------------------------------------------------------------------
# CORE LOGIC & STATE PERSISTENCE
# -----------------------------------------------------------------------------
def load_scenario(preset_name: str):
    data = CATALOG_TEMPLATES[preset_name]
    ss = st.session_state
    ss.preset_key = preset_name
    ss.scenario_title = data["judul"]
    ss.scenario_desc = data["deskripsi"]
    ss.inputs = copy.deepcopy(data["inputs"])
    ss.output_var = copy.deepcopy(data["output"])
    ss.min_satisfaction = len(data["inputs"]) // 2 + 1
    ss.rules = buat_rules_otomatis(ss.inputs, ss.output_var, ss.min_satisfaction)
    ss.properties_df = pd.DataFrame(copy.deepcopy(data["objek"]))
    ss.thresholds = {"sangat_layak": 75.0, "layak": 50.0, "kurang_layak": 25.0}


def initialize_environment():
    if "inputs" not in st.session_state:
        load_scenario("Apartemen")


def sanitize_dataframe(df: pd.DataFrame, inputs: list[Variabel]) -> pd.DataFrame:
    cleaned = df.copy()
    expected_cols = ["Kode", "Nama Objek"] + [v.nama for v in inputs]
    for col in expected_cols:
        if col not in cleaned.columns:
            if col == "Kode":
                cleaned[col] = [f"OB-{i+1:02d}" for i in range(len(cleaned))]
            elif col == "Nama Objek":
                cleaned[col] = [f"Property {i+1}" for i in range(len(cleaned))]
            else:
                var_match = next(v for v in inputs if v.nama == col)
                cleaned[col] = round((var_match.minimum + var_match.maksimum) / 2, 2)

    cleaned = cleaned[expected_cols].copy().reset_index(drop=True)
    for i in range(len(cleaned)):
        if pd.isna(cleaned.at[i, "Kode"]) or not str(cleaned.at[i, "Kode"]).strip():
            cleaned.at[i, "Kode"] = f"OB-{i+1:02d}"
        if pd.isna(cleaned.at[i, "Nama Objek"]) or not str(cleaned.at[i, "Nama Objek"]).strip():
            cleaned.at[i, "Nama Objek"] = f"Property {i+1}"
        for v in inputs:
            current_val = cleaned.at[i, v.nama]
            if pd.isna(current_val):
                cleaned.at[i, v.nama] = round((v.minimum + v.maksimum) / 2, 2)
            else:
                cleaned.at[i, v.nama] = float(current_val)
    return cleaned


def compute_evaluations(df: pd.DataFrame, inputs, output_var, rules, thresholds):
    eval_rows = []
    for _, row in df.iterrows():
        crisp_inputs = [float(row[v.nama]) for v in inputs]
        res = tsukamoto(inputs, output_var, rules, crisp_inputs)
        z = res["z"]
        record = {
            "Kode": str(row["Kode"]),
            "Nama Objek": str(row["Nama Objek"]),
        }
        for v, val in zip(inputs, crisp_inputs):
            record[v.nama] = round(val, 2)
        record["Skor (z)"] = round(z, 2)
        record["Kategori"] = kategori_dinamis(z, thresholds)
        eval_rows.append(record)

    if not eval_rows:
        return pd.DataFrame(columns=["Rank", "Kode", "Nama Objek", "Skor (z)", "Kategori"])

    out_df = pd.DataFrame(eval_rows).sort_values("Skor (z)", ascending=False).reset_index(drop=True)
    out_df.insert(0, "Rank", range(1, len(out_df) + 1))
    return out_df


def render_pill(category_name: str) -> str:
    meta = CATEGORY_METRICS.get(category_name, {"color": "#94a3b8", "pill_class": "pill-blue", "label": ""})
    return f'<span class="status-pill {meta["pill_class"]}">{category_name}</span>'


# -----------------------------------------------------------------------------
# APP BOOTSTRAP
# -----------------------------------------------------------------------------
initialize_environment()
ss = st.session_state
ss.properties_df = sanitize_dataframe(ss.properties_df, ss.inputs)

active_inputs = ss.inputs
active_output = ss.output_var
active_rules = ss.rules
active_thresholds = ss.thresholds

ranking_df = compute_evaluations(ss.properties_df, active_inputs, active_output, active_rules, active_thresholds)
winner_record = ranking_df.iloc[0] if len(ranking_df) > 0 else None
mean_score = ranking_df["Skor (z)"].mean() if len(ranking_df) > 0 else 0
passing_units = int(ranking_df["Kategori"].isin(["Sangat Layak", "Layak"]).sum()) if len(ranking_df) > 0 else 0

# -----------------------------------------------------------------------------
# SIDEBAR NAVIGATION & CONTROLS
# -----------------------------------------------------------------------------
with st.sidebar:
    if LOGO_B64:
        st.markdown(
            f"""
        <div style="display:flex; align-items:center; gap:0.85rem; padding-bottom:1rem; border-bottom:1px solid rgba(255,255,255,0.08); margin-bottom:1.25rem;">
            <div style="width:42px; height:42px; border-radius:10px; overflow:hidden; border:1px solid rgba(255,255,255,0.15); flex-shrink:0;">
                <img src="data:image/jpeg;base64,{LOGO_B64}" style="width:100%; height:100%; object-fit:cover;">
            </div>
            <div>
                <div style="font-size:1.15rem; font-weight:800; color:#ffffff; letter-spacing:-0.02em;">SCBD <span style="color:#38bdf8;">app</span></div>
                <div style="font-size:0.7rem; color:#64748b; font-weight:600; letter-spacing:0.04em;">DECISION INTELLIGENCE</div>
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown("### SCBD app")
        st.caption("Decision Intelligence System")

    st.markdown("**Studi Kasus / Presets**")
    catalog_keys = list(CATALOG_TEMPLATES.keys())
    preset_idx = catalog_keys.index(ss.preset_key) if ss.preset_key in catalog_keys else 0
    selected_preset = st.selectbox("Template Seleksi", catalog_keys, index=preset_idx, label_visibility="collapsed")
    if st.button("Terapkan Template", use_container_width=True):
        load_scenario(selected_preset)
        st.rerun()

    st.markdown("---")
    st.markdown("**Pengaturan Metadata**")
    ss.scenario_title = st.text_input("Judul Kasus", value=ss.scenario_title)
    ss.scenario_desc = st.text_area("Deskripsi Analisis", value=ss.scenario_desc, height=65)

    st.markdown("---")
    st.markdown("**Status Model Aktif**")
    sc1, sc2, sc3 = st.columns(3)
    sc1.metric("Kriteria", len(active_inputs))
    sc2.metric("Rules", len(active_rules))
    sc3.metric("Objek", len(ss.properties_df))

    st.markdown("---")
    csv_export_data = ranking_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Unduh Hasil Rekomendasi (.csv)",
        data=csv_export_data,
        file_name="scbd_housing_feasibility.csv",
        mime="text/csv",
        use_container_width=True,
    )
    st.caption("Release: **SCBD Engine Enterprise 2.5**")

# -----------------------------------------------------------------------------
# ENTERPRISE TOP NAVBAR
# -----------------------------------------------------------------------------
logo_render = (
    f'<div class="header-logo-frame"><img src="data:image/jpeg;base64,{LOGO_B64}"></div>'
    if LOGO_B64
    else '<div class="header-logo-frame"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-width="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path></svg></div>'
)

st.markdown(
    f"""
<div class="enterprise-header">
    <div class="header-brand-wrap">
        {logo_render}
        <div>
            <h1 class="brand-text-h1">SCBD <span style="color:#38bdf8;">app</span></h1>
            <p class="brand-text-sub">SISTEM CERDAS BERBASIS DATA • ENTERPRISE HOUSING DECISION SUPPORT</p>
        </div>
    </div>
    <div class="sys-status-badge">
        <span class="pulse-indicator"></span>
        <span>Engine Tsukamoto Active</span>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# EXECUTIVE HERO OVERVIEW
# -----------------------------------------------------------------------------
st.markdown(
    f"""
<div class="executive-hero">
    <div class="hero-tagline">Project Overview & Intelligence Benchmark</div>
    <h2 class="hero-case-title">{ss.scenario_title}</h2>
    <p class="hero-case-desc">{ss.scenario_desc}</p>
    <div class="metrics-row">
        <div class="metric-tile">
            <div class="metric-tile-lbl">Total Alternatif</div>
            <div class="metric-tile-val">{len(ss.properties_df)} Unit</div>
        </div>
        <div class="metric-tile">
            <div class="metric-tile-lbl">Dimensi Evaluasi</div>
            <div class="metric-tile-val">{len(active_inputs)} Kriteria</div>
        </div>
        <div class="metric-tile">
            <div class="metric-tile-lbl">Aturan Inferensi</div>
            <div class="metric-tile-val">{len(active_rules)} Rules</div>
        </div>
        <div class="metric-tile">
            <div class="metric-tile-lbl">Memenuhi Standar</div>
            <div class="metric-tile-val">{passing_units} Unit</div>
        </div>
        <div class="metric-tile">
            <div class="metric-tile-lbl">Skor Rata-Rata (z)</div>
            <div class="metric-tile-val">{mean_score:.2f}</div>
        </div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# ENTERPRISE WORKSPACE TABS
# -----------------------------------------------------------------------------
tab_rankings, tab_analytics, tab_config, tab_docs = st.tabs(
    [
        "Rekomendasi & Peringkat",
        "Kalkulasi & Fuzzifikasi",
        "Konfigurasi Model",
        "Metodologi & Teori",
    ]
)

# =============================================================================
# TAB 1: REKOMENDASI & PERINGKAT
# =============================================================================
with tab_rankings:
    # Top Winner Showcase
    if winner_record is not None:
        winner_cat = winner_record["Kategori"]
        pill_html = render_pill(winner_cat)

        st.markdown(
            f"""
        <div class="spotlight-card">
            <div>
                <div class="spotlight-eyebrow">Rekomendasi Terbaik Berdasarkan Analisis Inferensi</div>
                <h3 class="spotlight-prop-name">{winner_record['Nama Objek']} <span style="font-size:0.9rem; color:#64748b; font-weight:600;">({winner_record['Kode']})</span></h3>
                <div style="margin-top:0.4rem; display:flex; align-items:center; gap:0.6rem;">
                    {pill_html}
                    <span style="font-size:0.8rem; color:#94a3b8;">Menempati peringkat tertinggi dengan nilai defuzzifikasi terbaik</span>
                </div>
            </div>
            <div class="spotlight-score-box">
                <div class="spotlight-score-num">{winner_record['Skor (z)']:.2f}</div>
                <div class="spotlight-score-lbl">Indeks Kelayakan (0 - 100)</div>
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    # Property Data Management Section
    st.markdown('<div class="enterprise-section-title">Manajemen Data Alternatif Hunian</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="enterprise-section-sub">'
        'Ubah nama dan parameter nilai langsung pada sel tabel. '
        'Gunakan baris kosong paling bawah (+) untuk menambah unit baru, atau centang kotak di sisi kiri dan tekan '
        'tombol <b>Delete</b> untuk menghapus baris unit.'
        '</p>',
        unsafe_allow_html=True,
    )

    # Dedicated Fast Entry Form
    with st.expander("Entri Unit Hunian Baru (Form Tambah Cepat)", expanded=False):
        with st.form("form_add_fast_property"):
            fc1, fc2 = st.columns(2)
            prop_code = fc1.text_input("Kode Properti", value=f"OB-{len(ss.properties_df)+1:02d}")
            prop_title = fc2.text_input("Nama Objek / Apartemen", value="Apartemen Baru")

            p_cols = st.columns(len(active_inputs))
            new_input_payload = {}
            for col, v in zip(p_cols, active_inputs):
                avg_val = round((v.minimum + v.maksimum) / 2, 2)
                new_input_payload[v.nama] = col.number_input(
                    f"{v.nama} ({v.satuan})",
                    min_value=float(v.minimum),
                    max_value=float(v.maksimum),
                    value=float(avg_val),
                )

            if st.form_submit_button("Tambahkan ke Database Properti", use_container_width=True):
                entry = {"Kode": prop_code, "Nama Objek": prop_title, **new_input_payload}
                ss.properties_df = pd.concat([ss.properties_df, pd.DataFrame([entry])], ignore_index=True)
                ss.properties_df = sanitize_dataframe(ss.properties_df, active_inputs)
                st.success(f"Unit '{prop_title}' berhasil ditambahkan ke dalam model.")
                st.rerun()

    # Column configuration
    col_setup = {
        "Kode": st.column_config.TextColumn("Kode", width="small", required=True),
        "Nama Objek": st.column_config.TextColumn("Nama Objek Hunian", width="medium", required=True),
    }
    for v in active_inputs:
        col_setup[v.nama] = st.column_config.NumberColumn(
            f"{v.nama} ({v.satuan})",
            min_value=float(v.minimum),
            max_value=float(v.maksimum),
            format="%.2f",
            help=f"Rentang parameter: {v.minimum:g} – {v.maksimum:g} {v.satuan} | Optimum: {v.himpunan_baik}",
        )

    grid_edited = st.data_editor(
        ss.properties_df,
        column_config=col_setup,
        num_rows="dynamic",
        hide_index=True,
        use_container_width=True,
        key="master_property_editor",
    )
    grid_sanitized = sanitize_dataframe(grid_edited, active_inputs)
    if not grid_sanitized.equals(ss.properties_df):
        ss.properties_df = grid_sanitized
        st.rerun()

    st.markdown("---")

    # Visual Analytics Grid
    col_viz1, col_viz2 = st.columns([1.1, 1.25])

    with col_viz1:
        st.markdown('<div class="enterprise-section-title">Peringkat Kelayakan Relatif</div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="enterprise-section-sub">Distribusi skor defuzzifikasi Tsukamoto tiap properti.</p>',
            unsafe_allow_html=True,
        )

        domain_k = list(CATEGORY_METRICS.keys())
        range_k = [CATEGORY_METRICS[k]["color"] for k in domain_k]

        chart_ranking = (
            alt.Chart(ranking_df)
            .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6, height=28)
            .encode(
                x=alt.X(
                    "Skor (z):Q",
                    scale=alt.Scale(domain=[active_output.minimum, active_output.maksimum]),
                    title=f"Skor {active_output.nama} (z)",
                ),
                y=alt.Y("Nama Objek:N", sort="-x", title=None),
                color=alt.Color(
                    "Kategori:N",
                    scale=alt.Scale(domain=domain_k, range=range_k),
                    legend=alt.Legend(orient="bottom", title=None),
                ),
                tooltip=["Rank:Q", "Kode:N", "Nama Objek:N", "Skor (z):Q", "Kategori:N"],
            )
        )
        chart_score_lbl = (
            alt.Chart(ranking_df)
            .mark_text(align="left", dx=6, fontSize=12, fontWeight="bold", color="#ffffff")
            .encode(x="Skor (z):Q", y=alt.Y("Nama Objek:N", sort="-x"), text=alt.Text("Skor (z):Q", format=".2f"))
        )
        st.altair_chart(
            (chart_ranking + chart_score_lbl).properties(height=max(250, 44 * len(ranking_df))),
            use_container_width=True,
        )

    with col_viz2:
        st.markdown('<div class="enterprise-section-title">Kesesuaian Multi-Dimensi (%)</div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="enterprise-section-sub">Analisis perbandingan keunggulan kriteria (100% = nilai optimal).</p>',
            unsafe_allow_html=True,
        )

        norm_records = []
        for _, r_item in ranking_df.iterrows():
            for v_item in active_inputs:
                degree_up = v_item.naik(float(r_item[v_item.nama]))
                quality = (1 - degree_up) * 100 if v_item.arah_baik == "menurun" else degree_up * 100
                norm_records.append(
                    {
                        "Properti": r_item["Nama Objek"],
                        "Kriteria": v_item.nama,
                        "Kualitas (%)": round(quality, 1),
                        "Nilai": f"{r_item[v_item.nama]} {v_item.satuan}",
                    }
                )
        df_norm = pd.DataFrame(norm_records)
        chart_norm = (
            alt.Chart(df_norm)
            .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
            .encode(
                x=alt.X("Kriteria:N", title=None, axis=alt.Axis(labelAngle=-15)),
                y=alt.Y("Kualitas (%):Q", scale=alt.Scale(domain=[0, 100]), title="Tingkat Kesesuaian (%)"),
                xOffset="Properti:N",
                color=alt.Color("Properti:N", legend=alt.Legend(orient="bottom", title=None)),
                tooltip=["Properti:N", "Kriteria:N", "Nilai:N", "Kualitas (%):Q"],
            )
            .properties(height=max(250, 44 * len(ranking_df)))
        )
        st.altair_chart(chart_norm, use_container_width=True)

    # Master Table Display
    st.markdown('<div class="enterprise-section-title">Ringkasan Tabel Evaluasi</div>', unsafe_allow_html=True)
    st.dataframe(
        ranking_df,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Rank": st.column_config.NumberColumn("Rank", width="small"),
            "Skor (z)": st.column_config.ProgressColumn(
                "Skor Indeks Kelayakan",
                min_value=float(active_output.minimum),
                max_value=float(active_output.maksimum),
                format="%.2f",
            ),
        },
    )

# =============================================================================
# TAB 2: KALKULASI & FUZZIFIKASI
# =============================================================================
with tab_analytics:
    st.markdown('<div class="enterprise-section-title">Audit Perhitungan Matematika Fuzzy Tsukamoto</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="enterprise-section-sub">'
        'Verifikasi alur perhitungan langkah demi langkah dari nilai crisp, fuzzifikasi, evaluasi rule min, hingga defuzzifikasi.'
        '</p>',
        unsafe_allow_html=True,
    )

    calc_mode = st.radio(
        "Sumber Nilai Uji:",
        ["Evaluasi Unit Terdaftar", "Simulasi Mandiri (What-If Analysis)"],
        horizontal=True,
    )

    evaluation_vector = []
    subject_title = "Simulasi Interaktif"

    if calc_mode == "Evaluasi Unit Terdaftar" and len(ss.properties_df) > 0:
        property_names = [f"{r['Kode']} — {r['Nama Objek']}" for _, r in ss.properties_df.iterrows()]
        selected_prop = st.selectbox("Pilih Properti untuk Diaudit:", property_names)
        sel_idx = property_names.index(selected_prop)
        chosen_row = ss.properties_df.iloc[sel_idx]
        subject_title = chosen_row["Nama Objek"]
        evaluation_vector = [float(chosen_row[v.nama]) for v in active_inputs]

        val_columns = st.columns(len(active_inputs))
        for col, v, val in zip(val_columns, active_inputs, evaluation_vector):
            col.metric(v.nama, f"{val:g} {v.satuan}")
    else:
        st.caption("Ubah parameter input untuk mensimulasikan nilai kelayakan secara instan:")
        sim_cols = st.columns(min(4, max(1, len(active_inputs))))
        for i, v in enumerate(active_inputs):
            col = sim_cols[i % len(sim_cols)]
            median_v = round((v.minimum + v.maksimum) / 2, 2)
            granularity = max(round((v.maksimum - v.minimum) / 100, 4), 0.01)
            slider_val = col.slider(
                f"{v.nama} ({v.satuan})",
                min_value=float(v.minimum),
                max_value=float(v.maksimum),
                value=float(median_v),
                step=float(granularity),
                key=f"tsukamoto_sim_{v.nama}",
            )
            evaluation_vector.append(float(slider_val))

    # Computational Inference
    audit_res = tsukamoto(active_inputs, active_output, active_rules, evaluation_vector)
    score_z = audit_res["z"]
    category_z = kategori_dinamis(score_z, active_thresholds)
    category_pill = render_pill(category_z)

    # Summary Audit Banner
    st.markdown(
        f"""
    <div style="background:rgba(255,255,255,0.025); border:1px solid rgba(255,255,255,0.09); border-radius:14px; padding:1.2rem 1.6rem; margin:1rem 0 1.5rem 0; display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:1rem;">
        <div>
            <div style="font-size:0.7rem; font-weight:700; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.06em;">Objek Audit</div>
            <div style="font-size:1.35rem; font-weight:800; color:#ffffff;">{subject_title}</div>
            <div style="margin-top:0.35rem;">{category_pill}</div>
        </div>
        <div style="text-align:right;">
            <div style="font-size:2.4rem; font-weight:900; color:#38bdf8; line-height:1;">{score_z:.2f}</div>
            <div style="font-size:0.72rem; color:var(--text-muted); font-weight:600; text-transform:uppercase;">Skor Indeks Kelayakan Akhir</div>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Stage 1: Fuzzifikasi
    st.markdown(
        """
    <div class="workflow-stage-bar">
        <span class="stage-counter">TAHAP 01</span>
        <span class="stage-title">Fuzzifikasi Nilai Crisp ke Derajat Keanggotaan (μ)</span>
    </div>
    """,
        unsafe_allow_html=True,
    )

    fuzz_audit_rows = []
    for var, val, deg in zip(active_inputs, evaluation_vector, audit_res["derajat"]):
        rng = var.maksimum - var.minimum
        val_clamped = min(max(val, var.minimum), var.maksimum)
        for h_idx, (h_name, mu_val) in enumerate(deg.items()):
            eq_str = (
                f"({var.maksimum:g} - {val_clamped:g}) / ({var.maksimum:g} - {var.minimum:g}) = {mu_val:.4f}"
                if h_idx == 0
                else f"({val_clamped:g} - {var.minimum:g}) / ({var.maksimum:g} - {var.minimum:g}) = {mu_val:.4f}"
            )
            fuzz_audit_rows.append(
                {
                    "Dimensi Kriteria": f"{var.nama} (x = {val:g} {var.satuan})",
                    "Himpunan": h_name,
                    "Tipe Fungsi": "Kurva Linear Menurun" if h_idx == 0 else "Kurva Linear Menaik",
                    "Persamaan Linear": eq_str if rng > 0 else "0.0000",
                    "Derajat (μ)": round(mu_val, 4),
                }
            )
    st.dataframe(pd.DataFrame(fuzz_audit_rows), hide_index=True, use_container_width=True)

    # Linear Membership Curves Grid
    st.markdown('<div class="enterprise-section-title">Kurva Fungsi Keanggotaan Linear Input</div>', unsafe_allow_html=True)
    curve_grid = st.columns(min(3, max(1, len(active_inputs))))
    for i, (var, val) in enumerate(zip(active_inputs, evaluation_vector)):
        with curve_grid[i % len(curve_grid)]:
            n_samples = 101
            sample_xs = [var.minimum + s * (var.maksimum - var.minimum) / (n_samples - 1) for s in range(n_samples)]
            c_data = []
            for sx in sample_xs:
                for h_label, h_mu in var.derajat(sx).items():
                    c_data.append({"x": sx, "Derajat (μ)": h_mu, "Himpunan": h_label})
            df_curv = pd.DataFrame(c_data)

            x_c = min(max(float(val), var.minimum), var.maksimum)
            pt_data = pd.DataFrame([{"x": x_c, "Derajat (μ)": mu, "Himpunan": h} for h, mu in var.derajat(x_c).items()])
            rule_df = pd.DataFrame([{"x": x_c}])

            color_scale = alt.Scale(domain=list(var.himpunan), range=["#f97316", "#38bdf8"])
            ch_line = (
                alt.Chart(df_curv)
                .mark_line(strokeWidth=2.2)
                .encode(
                    x=alt.X("x:Q", title=f"{var.nama} ({var.satuan})"),
                    y=alt.Y("Derajat (μ):Q", scale=alt.Scale(domain=[0, 1.05])),
                    color=alt.Color("Himpunan:N", scale=color_scale, legend=alt.Legend(orient="bottom", title=None)),
                )
            )
            ch_rule = alt.Chart(rule_df).mark_rule(color="#ef4444", strokeDash=[4, 4]).encode(x="x:Q")
            ch_pts = (
                alt.Chart(pt_data)
                .mark_point(size=80, filled=True, stroke="#ffffff", strokeWidth=1.5)
                .encode(x="x:Q", y="Derajat (μ):Q", color=alt.Color("Himpunan:N", scale=color_scale, legend=None))
            )
            st.altair_chart(
                (ch_line + ch_rule + ch_pts).properties(height=210, title=f"{var.nama} (x = {val:g})"),
                use_container_width=True,
            )

    # Stage 2: Inferensi Rule
    st.markdown(
        """
    <div class="workflow-stage-bar">
        <span class="stage-counter">TAHAP 02</span>
        <span class="stage-title">Evaluasi Rule (Operator Zadeh AND) & Inferensi Nilai Tegas (zᵢ)</span>
    </div>
    """,
        unsafe_allow_html=True,
    )

    filter_active_rules = st.checkbox("Hanya tampilkan aturan aktif (α-predikat > 0)", value=False)
    rule_audit_records = []
    for h in audit_res["rules"]:
        if filter_active_rules and h["alpha"] <= 0:
            continue
        cond_mu = [f"{d[k]:.3f}" for d, k in zip(audit_res["derajat"], h["kondisi"])]
        rule_audit_records.append(
            {
                "Rule": h["rule"],
                "Antecedents (Kondisi)": " DAN ".join(h["kondisi"]),
                "Derajat Min": f"min({', '.join(cond_mu)})",
                "α-predikat": round(h["alpha"], 4),
                f"Konsekuen ({active_output.nama})": h["konsekuen"],
                "Nilai Tegas zᵢ": round(h["z"], 2),
                "αᵢ × zᵢ": round(h["alpha"] * h["z"], 3),
            }
        )
    df_audit_rules = pd.DataFrame(rule_audit_records)
    st.dataframe(df_audit_rules, hide_index=True, use_container_width=True)

    # Stage 3: Defuzzifikasi
    st.markdown(
        """
    <div class="workflow-stage-bar">
        <span class="stage-counter">TAHAP 03</span>
        <span class="stage-title">Defuzzifikasi Rata-Rata Terbobot (Weighted Average)</span>
    </div>
    """,
        unsafe_allow_html=True,
    )

    total_alpha = sum(h["alpha"] for h in audit_res["rules"])
    total_az = sum(h["alpha"] * h["z"] for h in audit_res["rules"])

    defuz_col1, defuz_col2 = st.columns([1.1, 1.2])

    with defuz_col1:
        st.markdown("**Formula Matematis Rata-Rata Terbobot:**")
        st.latex(
            r"z = \frac{\sum_{i=1}^{n} (\alpha_i \times z_i)}{\sum_{i=1}^{n} \alpha_i}"
            rf" = \frac{{{total_az:.3f}}}{{{total_alpha:.4f}}} = {score_z:.2f}"
        )
        st.info(
            f"**Kesimpulan Defuzzifikasi:** Akumulasi $\\sum \\alpha_i = {total_alpha:.4f}$ dan "
            f"$\\sum (\\alpha_i \\times z_i) = {total_az:.3f}$ memetakan nilai kelayakan tegas "
            f"pada **z = {score_z:.2f}** ({category_z})."
        )

    with defuz_col2:
        out_samples = [active_output.minimum + s * (active_output.maksimum - active_output.minimum) / 100 for s in range(101)]
        out_curve_data = []
        for ox in out_samples:
            for oh, omu in active_output.derajat(ox).items():
                out_curve_data.append({"z": ox, "Derajat (μ)": omu, "Himpunan": oh})
        df_out_curve = pd.DataFrame(out_curve_data)

        ch_out_line = (
            alt.Chart(df_out_curve)
            .mark_line(strokeWidth=2.2)
            .encode(
                x=alt.X("z:Q", title=f"Skor {active_output.nama}"),
                y=alt.Y("Derajat (μ):Q", scale=alt.Scale(domain=[0, 1.05])),
                color=alt.Color(
                    "Himpunan:N",
                    scale=alt.Scale(domain=list(active_output.himpunan), range=["#f43f5e", "#10b981"]),
                    legend=alt.Legend(orient="bottom", title=None),
                ),
            )
        )
        z_mark = pd.DataFrame([{"z": score_z, "label": f"z = {score_z:.2f}"}])
        ch_z_line = alt.Chart(z_mark).mark_rule(color="#38bdf8", strokeWidth=2.5).encode(x="z:Q")
        ch_z_text = (
            alt.Chart(z_mark)
            .mark_text(align="left", dx=6, dy=-6, fontWeight="bold", color="#38bdf8", fontSize=13)
            .encode(x="z:Q", y=alt.value(20), text="label:N")
        )
        st.altair_chart(
            (ch_out_line + ch_z_line + ch_z_text).properties(height=230, title=f"Posisi Nilai Tegas pada {active_output.nama}"),
            use_container_width=True,
        )

# =============================================================================
# TAB 3: KONFIGURASI MODEL
# =============================================================================
with tab_config:
    st.markdown('<div class="enterprise-section-title">Konfigurasi Dimensi Kriteria Input</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="enterprise-section-sub">'
        'Ubah parameter kriteria, satuan pengukuran, interval nilai, serta arah sisi menguntungkan. '
        'Tambah kriteria baru pada baris kosong (+).'
        '</p>',
        unsafe_allow_html=True,
    )

    kriteria_config_df = pd.DataFrame(
        [
            {
                "Nama Kriteria": v.nama,
                "Satuan": v.satuan,
                "Minimum": float(v.minimum),
                "Maksimum": float(v.maksimum),
                "Label Menurun": v.himpunan[0],
                "Label Menaik": v.himpunan[1],
                "Sisi Optimum": v.arah_baik,
            }
            for v in active_inputs
        ]
    )

    edited_kriteria_matrix = st.data_editor(
        kriteria_config_df,
        num_rows="dynamic",
        hide_index=True,
        use_container_width=True,
        key="master_kriteria_editor",
        column_config={
            "Nama Kriteria": st.column_config.TextColumn("Nama Kriteria", required=True),
            "Satuan": st.column_config.TextColumn("Satuan Ukur", required=True),
            "Minimum": st.column_config.NumberColumn("Batas Min", format="%.2f", required=True),
            "Maksimum": st.column_config.NumberColumn("Batas Max", format="%.2f", required=True),
            "Label Menurun": st.column_config.TextColumn("Himpunan Menurun", required=True),
            "Label Menaik": st.column_config.TextColumn("Himpunan Menaik", required=True),
            "Sisi Optimum": st.column_config.SelectboxColumn(
                "Sisi Menguntungkan",
                options=["menurun", "menaik"],
                required=True,
                help="'menurun' jika nilai rendah lebih disukai (misal Harga murah, Jarak dekat). 'menaik' jika nilai tinggi lebih disukai (Fasilitas lengkap).",
            ),
        },
    )

    if st.button("Terapkan Konfigurasi Kriteria", type="primary"):
        is_valid = True
        fresh_inputs = []
        registered_names = set()

        if len(edited_kriteria_matrix) == 0:
            st.error("Model wajib memiliki minimal 1 kriteria input.")
            is_valid = False

        for idx, row in edited_kriteria_matrix.iterrows():
            name_c = str(row["Nama Kriteria"]).strip() if not pd.isna(row["Nama Kriteria"]) else f"C{idx+1}"
            unit_c = str(row["Satuan"]).strip() if not pd.isna(row["Satuan"]) else "skor"
            min_c = 0.0 if pd.isna(row["Minimum"]) else float(row["Minimum"])
            max_c = 100.0 if pd.isna(row["Maksimum"]) else float(row["Maksimum"])
            h0_c = str(row["Label Menurun"]).strip().upper() if not pd.isna(row["Label Menurun"]) else "MINIMAL"
            h1_c = str(row["Label Menaik"]).strip().upper() if not pd.isna(row["Label Menaik"]) else "MAKSIMAL"
            opt_c = row["Sisi Optimum"] if row["Sisi Optimum"] in ("menurun", "menaik") else "menurun"

            if not name_c or name_c in registered_names:
                st.error(f"Nama kriteria '{name_c}' tidak boleh kosong atau terduplikasi.")
                is_valid = False
                break
            if max_c <= min_c:
                st.error(f"Kriteria '{name_c}': Batas Maksimum ({max_c}) wajib lebih besar dari Minimum ({min_c}).")
                is_valid = False
                break
            if h0_c == h1_c:
                st.error(f"Kriteria '{name_c}': Label himpunan tidak boleh sama.")
                is_valid = False
                break

            registered_names.add(name_c)
            fresh_inputs.append(Variabel(name_c, unit_c, min_c, max_c, (h0_c, h1_c), opt_c))

        if is_valid:
            existing_df = ss.properties_df.copy()
            old_names = [v.nama for v in active_inputs]
            if len(fresh_inputs) == len(old_names):
                rename_map = {on: fn.nama for on, fn in zip(old_names, fresh_inputs) if on != fn.nama}
                existing_df = existing_df.rename(columns=rename_map)

            ss.inputs = fresh_inputs
            ss.properties_df = sanitize_dataframe(existing_df, fresh_inputs)
            ss.min_satisfaction = min(len(fresh_inputs), max(1, len(fresh_inputs) // 2 + 1))
            ss.rules = buat_rules_otomatis(fresh_inputs, ss.output_var, ss.min_satisfaction)
            st.success("Konfigurasi kriteria diperbarui dan basis aturan disinkronkan.")
            st.rerun()

    st.markdown("---")

    cfg_c1, cfg_c2 = st.columns(2)

    with cfg_c1:
        st.markdown('<div class="enterprise-section-title">Parameter Output & Batas Kategori</div>', unsafe_allow_html=True)
        with st.form("form_output_configuration"):
            o_name = st.text_input("Nama Variabel Output", value=active_output.nama)
            o_unit = st.text_input("Satuan Output", value=active_output.satuan)
            o_c1, o_c2 = st.columns(2)
            o_min = o_c1.number_input("Batas Min Output", value=float(active_output.minimum))
            o_max = o_c2.number_input("Batas Max Output", value=float(active_output.maksimum))
            oh_c1, oh_c2 = st.columns(2)
            h0_label = oh_c1.text_input("Label Menurun", value=active_output.himpunan[0])
            h1_label = oh_c2.text_input("Label Menaik", value=active_output.himpunan[1])

            st.markdown("**Threshold Ambang Batas Kategori:**")
            th_c1, th_c2, th_c3 = st.columns(3)
            sl_thresh = th_c1.number_input("Sangat Layak ≥", value=float(active_thresholds["sangat_layak"]))
            l_thresh = th_c2.number_input("Layak ≥", value=float(active_thresholds["layak"]))
            kl_thresh = th_c3.number_input("Kurang Layak ≥", value=float(active_thresholds["kurang_layak"]))

            if st.form_submit_button("Simpan Parameter Output", use_container_width=True):
                if o_max <= o_min:
                    st.error("Batas maksimum output harus lebih tinggi dari minimum.")
                elif not (sl_thresh > l_thresh > kl_thresh):
                    st.error("Threshold harus berurutan: Sangat Layak > Layak > Kurang Layak.")
                else:
                    new_h0 = h0_label.strip().upper()
                    new_h1 = h1_label.strip().upper()
                    prev_h0, prev_h1 = active_output.himpunan

                    ss.output_var = Variabel(o_name.strip(), o_unit.strip(), float(o_min), float(o_max), (new_h0, new_h1), "menaik")
                    ss.rules = [(k, new_h1 if c == prev_h1 else new_h0) for k, c in ss.rules]
                    ss.thresholds = {
                        "sangat_layak": float(sl_thresh),
                        "layak": float(l_thresh),
                        "kurang_layak": float(kl_thresh),
                    }
                    st.success("Parameter output dan threshold berhasil disimpan.")
                    st.rerun()

    with cfg_c2:
        st.markdown(f'<div class="enterprise-section-title">Basis Aturan Inferensi ({len(active_rules)} Rules)</div>', unsafe_allow_html=True)
        r_gen_c1, r_gen_c2 = st.columns([1.5, 1])
        min_good_input = r_gen_c1.slider(
            f"Kondisi baik minimum untuk {active_output.himpunan[1]}",
            min_value=1,
            max_value=max(1, len(active_inputs)),
            value=min(ss.get("min_satisfaction", len(active_inputs) // 2 + 1), max(1, len(active_inputs))),
        )
        if r_gen_c2.button("Generate Otomatis", use_container_width=True):
            ss.min_satisfaction = min_good_input
            ss.rules = buat_rules_otomatis(active_inputs, active_output, min_good_input)
            st.rerun()

        rules_matrix_data = [
            {"Rule": f"R{i:02d}", "Antecedent (JIKA)": " DAN ".join(k), "Consequent (MAKA)": c}
            for i, (k, c) in enumerate(active_rules, 1)
        ]
        df_rules_editor = st.data_editor(
            pd.DataFrame(rules_matrix_data),
            hide_index=True,
            use_container_width=True,
            height=320,
            disabled=["Rule", "Antecedent (JIKA)"],
            column_config={
                "Rule": st.column_config.TextColumn("Rule", width="small"),
                "Consequent (MAKA)": st.column_config.SelectboxColumn(
                    f"MAKA {active_output.nama}",
                    options=list(active_output.himpunan),
                    required=True,
                ),
            },
            key="master_rule_editor",
        )

        manual_rules_sync = [(active_rules[i][0], df_rules_editor.iloc[i]["Consequent (MAKA)"]) for i in range(len(active_rules))]
        if manual_rules_sync != ss.rules:
            ss.rules = manual_rules_sync
            st.rerun()

# =============================================================================
# TAB 4: METODOLOGI & TEORI
# =============================================================================
with tab_docs:
    st.markdown('<div class="enterprise-section-title">Dokumentasi Metodologi Fuzzy Tsukamoto</div>', unsafe_allow_html=True)
    st.markdown(
        """
    Algoritma **Fuzzy Tsukamoto** merupakan salah satu model penalaran fuzzy yang paling terukur untuk Sistem Pendukung Keputusan (SPK). 
    Berbeda dengan metode Mamdani yang menghasilkan himpunan fuzzy pada tahap inferensi, metode Tsukamoto memetakan setiap aturan ke dalam 
    konsekuen fungsi monoton linear yang langsung menghasilkan nilai tegas (*crisp value* $z_i$).
    """
    )

    doc_col1, doc_col2 = st.columns(2)

    with doc_col1:
        st.markdown(
            f"""
        #### 1. Fuzzifikasi Linear
        Transformasi crisp input $x$ ke derajat keanggotaan $\\mu(x) \\in [0, 1]$:
        - **Fungsi Menaik:**
          $$\\mu_{{\\text{{naik}}}}(x) = \\begin{{cases}} 
          0, & x < a \\\\ 
          \\frac{{x - a}}{{b - a}}, & a \\le x \\le b \\\\ 
          1, & x > b 
          \\end{{cases}}$$
        - **Fungsi Menurun:**
          $$\\mu_{{\\text{{turun}}}}(x) = \\begin{{cases}} 
          1, & x < a \\\\ 
          \\frac{{b - x}}{{b - a}}, & a \\le x \\le b \\\\ 
          0, & x > b 
          \\end{{cases}}$$

        #### 2. Evaluasi Aturan & Operator Zadeh
        Untuk setiap aturan $R_i$, predikat $\\alpha_i$ ditentukan oleh nilai minimum dari seluruh kondisi:
        $$\\alpha_i = \\min(\\mu_1(x_1), \\mu_2(x_2), \\dots, \\mu_m(x_m))$$
        """
        )

    with doc_col2:
        st.markdown(
            f"""
        #### 3. Inferensi Konsekuen Monoton
        Tiap aturan $R_i$ menentukan nilai tegas $z_i$ pada himpunan output $[a_{{\\text{{out}}}}, b_{{\\text{{out}}}}]$:
        - Konsekuen Menaik: $z_i = a_{{\\text{{out}}}} + \\alpha_i \\times (b_{{\\text{{out}}}} - a_{{\\text{{out}}}})$
        - Konsekuen Menurun: $z_i = b_{{\\text{{out}}}} - \\alpha_i \\times (b_{{\\text{{out}}}} - a_{{\\text{{out}}}})$

        #### 4. Defuzzifikasi Weighted Average
        Nilai agregat akhir $z$ dihitung dengan rata-rata terbobot terhadap $\\alpha_i$:
        $$z = \\frac{{\\sum_{{i=1}}^{{n}} \\alpha_i \\cdot z_i}}{{\\sum_{{i=1}}^{{n}} \\alpha_i}}$$
        
        #### 5. Pemetaan Threshold Keputusan
        - **Sangat Layak**: $z \\ge {active_thresholds['sangat_layak']:g}$
        - **Layak**: ${active_thresholds['layak']:g} \\le z < {active_thresholds['sangat_layak']:g}$
        - **Kurang Layak**: ${active_thresholds['kurang_layak']:g} \\le z < {active_thresholds['layak']:g}$
        - **Tidak Layak**: $z < {active_thresholds['kurang_layak']:g}$
        """
        )

    st.markdown("---")
    st.caption("SCBD App · Enterprise Multi-Criteria Decision Support System")
