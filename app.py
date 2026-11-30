"""
SCBD — Sistem Cerdas Berbasis Data
SPK Kelayakan Hunian · Metode Fuzzy Tsukamoto
"""
import copy
import altair as alt
import pandas as pd
import streamlit as st

from fuzzy_core import (
    PRESETS, Variabel, buat_rules_otomatis, kategori_dinamis, tsukamoto,
)

# ═══════════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ═══════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="SCBD · Kelayakan Hunian",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════════════════════
# DESIGN SYSTEM — satu blok CSS bersih, tidak override komponen native
# ═══════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
/* ── Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family:'Inter',sans-serif !important; }

/* ── Sembunyikan chrome default Streamlit ── */
#MainMenu,footer,[data-testid="stToolbar"] { visibility:hidden; }
.block-container { padding:1.5rem 2.5rem 4rem !important; max-width:1300px; }

/* ── Topbar brand ── */
.brand-bar {
    display:flex; align-items:center; justify-content:space-between;
    padding:.6rem 0 1.2rem; border-bottom:2px solid #e2e8f0;
    margin-bottom:1.6rem;
}
.brand-logo {
    display:flex; align-items:center; gap:.75rem;
}
.brand-box {
    width:40px; height:40px; border-radius:12px;
    background:linear-gradient(135deg,#1d4ed8,#4f46e5);
    display:flex; align-items:center; justify-content:center;
    font-size:1.2rem; box-shadow:0 4px 12px rgba(29,78,216,.3);
}
.brand-name   { font-size:1.3rem; font-weight:800; color:#0f172a; letter-spacing:-.03em; }
.brand-tagline{ font-size:.72rem; color:#64748b; font-weight:500; margin-top:.05rem; }
.brand-pill {
    background:#eff6ff; border:1px solid #bfdbfe;
    color:#1d4ed8; border-radius:999px;
    padding:.25rem .9rem; font-size:.72rem; font-weight:700;
    letter-spacing:.05em; text-transform:uppercase;
}

/* ── Hero ── */
.hero {
    background:linear-gradient(135deg,#0f172a 0%,#1e3a8a 60%,#1d4ed8 100%);
    border-radius:20px; padding:2.2rem 2.6rem 2rem;
    margin-bottom:2rem; position:relative; overflow:hidden;
    box-shadow:0 20px 50px rgba(15,23,42,.22);
}
.hero::after {
    content:''; position:absolute; right:-80px; top:-80px;
    width:320px; height:320px; border-radius:50%;
    background:radial-gradient(circle,rgba(99,102,241,.3) 0%,transparent 70%);
    pointer-events:none;
}
.hero-eyebrow {
    display:inline-flex; align-items:center; gap:.35rem;
    background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.2);
    border-radius:999px; padding:.22rem .85rem;
    font-size:.7rem; font-weight:700; color:#bfdbfe;
    letter-spacing:.08em; text-transform:uppercase; margin-bottom:.85rem;
}
.hero h1 {
    font-size:2rem; font-weight:800; color:#fff;
    line-height:1.2; margin:0 0 .5rem; letter-spacing:-.02em;
}
.hero p { font-size:.95rem; color:rgba(255,255,255,.7); margin:0 0 1.5rem; }
.hero-stats { display:flex; gap:2rem; flex-wrap:wrap; }
.hs { display:flex; flex-direction:column; }
.hs-val { font-size:1.6rem; font-weight:800; color:#fff; line-height:1; }
.hs-lbl { font-size:.68rem; color:rgba(255,255,255,.5); font-weight:600;
           text-transform:uppercase; letter-spacing:.06em; margin-top:.2rem; }

/* ── Section header ── */
.sh {
    font-size:1rem; font-weight:700; color:#0f172a;
    margin:1.5rem 0 .4rem; padding-bottom:.5rem;
    border-bottom:2px solid #e2e8f0;
    display:flex; align-items:center; gap:.45rem;
}
.sh-sub { font-size:.82rem; color:#64748b; margin:-.2rem 0 .9rem; }

/* ── KPI cards ── */
.kpi-row { display:grid; grid-template-columns:repeat(4,1fr); gap:1rem; margin:1rem 0 1.4rem; }
.kpi {
    background:#fff; border-radius:16px;
    border:1px solid #e2e8f0; padding:1.1rem 1.3rem;
    box-shadow:0 1px 4px rgba(0,0,0,.05);
    position:relative; overflow:hidden;
}
.kpi::before {
    content:''; position:absolute; top:0; left:0;
    width:4px; height:100%; border-radius:4px 0 0 4px;
}
.kpi-blue::before   { background:#2563eb; }
.kpi-indigo::before { background:#4f46e5; }
.kpi-green::before  { background:#16a34a; }
.kpi-amber::before  { background:#d97706; }
.kpi-lbl { font-size:.7rem; font-weight:700; color:#94a3b8;
            text-transform:uppercase; letter-spacing:.07em; margin-bottom:.4rem; }
.kpi-val { font-size:1.7rem; font-weight:800; color:#0f172a;
            line-height:1.1; letter-spacing:-.02em; }
.kpi-sub { font-size:.78rem; color:#64748b; margin-top:.25rem; }

/* ── Result banner ── */
.result-banner {
    border-radius:14px; padding:1.2rem 1.6rem;
    display:flex; align-items:center; justify-content:space-between;
    color:#fff; margin:1rem 0 1.4rem; flex-wrap:wrap; gap:.8rem;
    box-shadow:0 8px 24px rgba(0,0,0,.12);
}
.rb-left  { display:flex; flex-direction:column; gap:.2rem; }
.rb-label { font-size:.72rem; font-weight:700; opacity:.7;
             text-transform:uppercase; letter-spacing:.07em; }
.rb-name  { font-size:1.1rem; font-weight:800; }
.rb-score { text-align:right; }
.rb-num   { font-size:2.6rem; font-weight:900; line-height:1; }
.rb-unit  { font-size:.8rem; opacity:.65; }

/* ── Badge ── */
.badge {
    display:inline-flex; align-items:center; gap:.3rem;
    padding:.22rem .75rem; border-radius:999px;
    font-size:.75rem; font-weight:700; color:#fff;
    letter-spacing:.02em;
}
.bg-green  { background:#16a34a; }
.bg-blue   { background:#2563eb; }
.bg-amber  { background:#d97706; }
.bg-red    { background:#dc2626; }
.bg-slate  { background:#64748b; }

/* ── Step pill ── */
.step-row { display:flex; gap:.9rem; align-items:flex-start; margin:1rem 0 .5rem; }
.step-pill {
    min-width:28px; height:28px; border-radius:50%;
    background:#1d4ed8; color:#fff; font-weight:800; font-size:.82rem;
    display:flex; align-items:center; justify-content:center;
    flex-shrink:0; margin-top:.1rem;
    box-shadow:0 3px 8px rgba(29,78,216,.35);
}
.step-body h4 { margin:0 0 .15rem; font-size:.95rem; font-weight:700; color:#0f172a; }
.step-body p  { margin:0; font-size:.83rem; color:#64748b; line-height:1.55; }

/* ── Info box ── */
.infobox {
    background:#eff6ff; border:1px solid #bfdbfe;
    border-left:4px solid #2563eb;
    border-radius:0 10px 10px 0;
    padding:.85rem 1.1rem; color:#1e3a8a;
    font-size:.88rem; line-height:1.6; margin:.6rem 0;
}

/* ── Panduan tabel ── */
.guide-tbl { width:100%; border-collapse:collapse; font-size:.88rem; }
.guide-tbl th {
    background:#f8fafc; color:#374151; font-weight:700;
    padding:.6rem 1rem; text-align:left; border-bottom:2px solid #e2e8f0;
}
.guide-tbl td { padding:.55rem 1rem; border-bottom:1px solid #f1f5f9; color:#374151; }
.guide-tbl tr:last-child td { border-bottom:none; }
.guide-tbl tr:hover td { background:#f8fafc; }
.guide-tbl code {
    background:#ede9fe; color:#5b21b6;
    padding:.1rem .4rem; border-radius:4px; font-size:.85em;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background:#0f172a !important;
    border-right:1px solid rgba(255,255,255,.07);
}
section[data-testid="stSidebar"] .block-container { padding:1.5rem 1.1rem !important; }
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] div { color:#cbd5e1 !important; }
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color:#f1f5f9 !important; }
section[data-testid="stSidebar"] input,
section[data-testid="stSidebar"] textarea {
    background:rgba(255,255,255,.07) !important;
    border:1px solid rgba(255,255,255,.12) !important;
    color:#f1f5f9 !important; border-radius:8px !important;
}
section[data-testid="stSidebar"] .stSelectbox > div > div {
    background:rgba(255,255,255,.07) !important;
    border:1px solid rgba(255,255,255,.12) !important;
    border-radius:8px !important;
}
section[data-testid="stSidebar"] hr { border-color:rgba(255,255,255,.1) !important; }
section[data-testid="stSidebar"] .stButton > button {
    background:linear-gradient(135deg,#1d4ed8,#4f46e5) !important;
    color:#fff !important; border:none !important;
    border-radius:10px !important; font-weight:700 !important;
    width:100% !important;
    box-shadow:0 4px 12px rgba(29,78,216,.35) !important;
}
section[data-testid="stSidebar"] .stDownloadButton > button {
    background:rgba(255,255,255,.08) !important;
    color:#93c5fd !important;
    border:1px solid rgba(147,197,253,.3) !important;
    border-radius:10px !important; font-weight:600 !important;
    width:100% !important;
}
section[data-testid="stSidebar"] .stMetric {
    background:rgba(255,255,255,.05) !important;
    border-radius:10px; padding:.5rem .7rem !important;
    border:1px solid rgba(255,255,255,.08) !important;
}
section[data-testid="stSidebar"] [data-testid="stMetricValue"] { color:#93c5fd !important; }
section[data-testid="stSidebar"] [data-testid="stMetricLabel"] { color:#94a3b8 !important; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap:.2rem; background:transparent !important;
    border-bottom:2px solid #e2e8f0 !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius:8px 8px 0 0 !important;
    padding:.5rem 1.1rem !important;
    font-weight:600 !important; font-size:.88rem !important;
    color:#64748b !important; background:transparent !important;
    border-bottom:2px solid transparent !important;
}
.stTabs [aria-selected="true"] {
    background:#eff6ff !important;
    color:#1d4ed8 !important;
    border-bottom:2px solid #1d4ed8 !important;
}

/* ── Primary button ── */
.stButton > button[kind="primary"] {
    background:linear-gradient(135deg,#1d4ed8,#4f46e5) !important;
    color:#fff !important; border:none !important;
    border-radius:10px !important; font-weight:700 !important;
    box-shadow:0 4px 14px rgba(29,78,216,.3) !important;
}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════
# KONSTANTA
# ═══════════════════════════════════════════════════════════════════════
WARNA = {
    "Sangat Layak": "#16a34a",
    "Layak":        "#2563eb",
    "Kurang Layak": "#d97706",
    "Tidak Layak":  "#dc2626",
}
EMOJI = {
    "Sangat Layak": "✅",
    "Layak":        "🔵",
    "Kurang Layak": "⚠️",
    "Tidak Layak":  "❌",
}
BADGE_CLASS = {
    "Sangat Layak": "bg-green",
    "Layak":        "bg-blue",
    "Kurang Layak": "bg-amber",
    "Tidak Layak":  "bg-red",
}

TEMPLATE_KOSONG = {
    "judul":     "Studi Kasus Kelayakan Hunian (Kustom)",
    "deskripsi": "Isi sendiri nama, kriteria, dan data hunian sesuai kebutuhan Anda.",
    "inputs": [
        Variabel("Jarak",      "km",         0.0, 10.0,  ("DEKAT",  "JAUH"),   "menurun"),
        Variabel("Harga Sewa", "juta/bln",   1.0, 10.0,  ("MURAH",  "MAHAL"),  "menurun"),
        Variabel("Fasilitas",  "skor 0-100", 0.0, 100.0, ("KURANG", "LENGKAP"),"menaik"),
    ],
    "output": Variabel("Kelayakan", "skor 0-100", 0.0, 100.0, ("RENDAH", "TINGGI"), "menaik"),
    "objek": [
        {"Kode":"OB1","Nama Objek":"Hunian A","Jarak":2.0,"Harga Sewa":3.0,"Fasilitas":70.0},
        {"Kode":"OB2","Nama Objek":"Hunian B","Jarak":5.0,"Harga Sewa":2.0,"Fasilitas":50.0},
    ],
}
SEMUA_TEMPLATE = {"✏️ Kustom (Isi Sendiri)": TEMPLATE_KOSONG, **PRESETS}


# ═══════════════════════════════════════════════════════════════════════
# SESSION STATE HELPERS
# ═══════════════════════════════════════════════════════════════════════
def muat_preset(nama: str):
    p  = SEMUA_TEMPLATE[nama]
    ss = st.session_state
    ss.preset_aktif    = nama
    ss.judul           = p["judul"]
    ss.deskripsi       = p["deskripsi"]
    ss.inputs          = copy.deepcopy(p["inputs"])
    ss.output_var      = copy.deepcopy(p["output"])
    ss.min_baik        = len(p["inputs"]) // 2 + 1
    ss.rules           = buat_rules_otomatis(ss.inputs, ss.output_var, ss.min_baik)
    ss.objek_df        = pd.DataFrame(copy.deepcopy(p["objek"]))
    ss.batas           = {"sangat_layak": 75.0, "layak": 50.0, "kurang_layak": 25.0}


def init():
    if "inputs" not in st.session_state:
        muat_preset("Apartemen")


def bersihkan(df: pd.DataFrame, inputs: list) -> pd.DataFrame:
    """Pastikan kolom sesuai kriteria aktif, isi default bila ada nilai kosong."""
    df    = df.copy()
    kolom = ["Kode", "Nama Objek"] + [v.nama for v in inputs]
    for col in kolom:
        if col not in df.columns:
            if   col == "Kode":       df[col] = [f"OB{i+1}" for i in range(len(df))]
            elif col == "Nama Objek": df[col] = [f"Objek {i+1}" for i in range(len(df))]
            else:
                v = next(x for x in inputs if x.nama == col)
                df[col] = round((v.minimum + v.maksimum) / 2, 2)
    df = df[kolom].copy().reset_index(drop=True)
    for i in range(len(df)):
        if pd.isna(df.at[i, "Kode"])       or not str(df.at[i, "Kode"]).strip():
            df.at[i, "Kode"] = f"OB{i+1}"
        if pd.isna(df.at[i, "Nama Objek"]) or not str(df.at[i, "Nama Objek"]).strip():
            df.at[i, "Nama Objek"] = f"Objek {i+1}"
        for v in inputs:
            val = df.at[i, v.nama]
            df.at[i, v.nama] = (
                round((v.minimum + v.maksimum) / 2, 2) if pd.isna(val) else float(val)
            )
    return df


def hitung_semua(df, inputs, out_var, rules, batas):
    """Hitung skor Tsukamoto semua baris, kembalikan DataFrame peringkat."""
    rows = []
    for _, r in df.iterrows():
        nilai = [float(r[v.nama]) for v in inputs]
        z     = tsukamoto(inputs, out_var, rules, nilai)["z"]
        d     = {"Kode": str(r["Kode"]), "Nama Objek": str(r["Nama Objek"])}
        for v, val in zip(inputs, nilai):
            d[v.nama] = round(val, 2)
        d["Skor (z)"] = round(z, 2)
        d["Kategori"] = kategori_dinamis(z, batas)
        rows.append(d)
    if not rows:
        return pd.DataFrame(columns=["Rank","Kode","Nama Objek","Skor (z)","Kategori"])
    out = pd.DataFrame(rows).sort_values("Skor (z)", ascending=False).reset_index(drop=True)
    out.insert(0, "Rank", range(1, len(out) + 1))
    return out


def badge(kat: str) -> str:
    return f'<span class="badge {BADGE_CLASS.get(kat,"bg-slate")}">{EMOJI.get(kat,"")} {kat}</span>'


# ═══════════════════════════════════════════════════════════════════════
# CHART HELPERS
# ═══════════════════════════════════════════════════════════════════════
def _kurva_df(var: Variabel, n: int = 251):
    xs = [var.minimum + i * (var.maksimum - var.minimum) / (n - 1) for i in range(n)]
    return pd.DataFrame(
        [{"x": x, "μ": mu, "Himpunan": h}
         for x in xs for h, mu in var.derajat(x).items()]
    )


def _base_props(title: str, h: int):
    return dict(
        height=h,
        title=alt.TitleParams(title, fontSize=14, fontWeight="bold",
                               anchor="start", color="#0f172a"),
    )


def chart_input(var: Variabel, x_val: float) -> alt.Chart:
    df  = _kurva_df(var)
    xc  = min(max(float(x_val), var.minimum), var.maksimum)
    pts = pd.DataFrame([{"x": xc, "μ": mu, "H": h}
                         for h, mu in var.derajat(xc).items()])
    vl  = pd.DataFrame([{"x": xc}])
    cs  = alt.Scale(domain=list(var.himpunan), range=["#f97316","#1d4ed8"])

    kurva = (alt.Chart(df).mark_line(strokeWidth=2.5)
             .encode(x=alt.X("x:Q", title=f"{var.nama}  ({var.satuan})",
                             scale=alt.Scale(domain=[var.minimum, var.maksimum])),
                     y=alt.Y("μ:Q", title="Derajat keanggotaan  μ(x)",
                             scale=alt.Scale(domain=[0, 1.1])),
                     color=alt.Color("Himpunan:N", scale=cs,
                                     legend=alt.Legend(title=None, orient="bottom",
                                                       labelFontSize=12)),
                     tooltip=["Himpunan:N",
                              alt.Tooltip("x:Q", format=".2f", title=var.nama),
                              alt.Tooltip("μ:Q", format=".3f", title="μ")]))
    garis = (alt.Chart(vl).mark_rule(color="#dc2626", strokeWidth=2, strokeDash=[5,4])
             .encode(x="x:Q"))
    titik = (alt.Chart(pts).mark_point(size=130, filled=True,
                                        stroke="#fff", strokeWidth=2)
             .encode(x="x:Q", y="μ:Q",
                     color=alt.Color("H:N", scale=cs, legend=None),
                     tooltip=["H:N",
                              alt.Tooltip("x:Q",format=".2f",title="x"),
                              alt.Tooltip("μ:Q",format=".3f",title="μ")]))
    return ((kurva + garis + titik)
            .properties(**_base_props(
                f"{var.nama}  —  input = {x_val:g} {var.satuan}", 240))
            .configure_axis(labelFontSize=12, titleFontSize=12)
            .configure_legend(labelFontSize=12))


def chart_output(out_var: Variabel, z: float, batas: dict) -> alt.Chart:
    df   = _kurva_df(out_var)
    cs   = alt.Scale(domain=list(out_var.himpunan), range=["#dc2626","#16a34a"])
    df_z = pd.DataFrame([{"x": z, "label": f"z = {z:.2f}"}])
    df_th = pd.DataFrame([
        {"x": batas["layak"],        "k": f"Layak  (≥{batas['layak']:g})"},
        {"x": batas["sangat_layak"], "k": f"Sangat Layak  (≥{batas['sangat_layak']:g})"},
    ])
    kurva  = (alt.Chart(df).mark_line(strokeWidth=2.5)
              .encode(x=alt.X("x:Q",
                              title=f"{out_var.nama}  ({out_var.satuan})",
                              scale=alt.Scale(domain=[out_var.minimum, out_var.maksimum])),
                      y=alt.Y("μ:Q", title="μ", scale=alt.Scale(domain=[0,1.1])),
                      color=alt.Color("Himpunan:N", scale=cs,
                                      legend=alt.Legend(title=None, orient="bottom",
                                                        labelFontSize=12))))
    skor   = (alt.Chart(df_z).mark_rule(color="#4f46e5", strokeWidth=2.5)
              .encode(x="x:Q"))
    teks   = (alt.Chart(df_z).mark_text(align="left", dx=8, dy=-8, fontSize=14,
                                         fontWeight="bold", color="#4f46e5")
              .encode(x="x:Q", y=alt.value(16), text="label:N"))
    thresh = (alt.Chart(df_th)
              .mark_rule(color="#94a3b8", strokeWidth=1.4, strokeDash=[4,4])
              .encode(x="x:Q", tooltip=["k:N"]))
    return ((kurva + thresh + skor + teks)
            .properties(**_base_props("Posisi Skor Akhir pada Kurva Output", 270))
            .configure_axis(labelFontSize=12, titleFontSize=12)
            .configure_legend(labelFontSize=12))


def chart_bar_rank(df_rank, out_var, batas) -> alt.Chart:
    domain_k = list(WARNA.keys())
    range_k  = list(WARNA.values())
    bars = (alt.Chart(df_rank).mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6)
            .encode(x=alt.X("Skor (z):Q",
                            scale=alt.Scale(domain=[out_var.minimum, out_var.maksimum]),
                            title="Skor Kelayakan  (z)"),
                    y=alt.Y("Nama Objek:N", sort="-x", title=None,
                            axis=alt.Axis(labelFontSize=13, labelFontWeight="bold")),
                    color=alt.Color("Kategori:N",
                                    scale=alt.Scale(domain=domain_k, range=range_k),
                                    legend=alt.Legend(title=None, orient="bottom",
                                                      labelFontSize=12)),
                    tooltip=["Rank:Q","Kode:N","Nama Objek:N","Skor (z):Q","Kategori:N"]))
    angka = (alt.Chart(df_rank)
             .mark_text(align="left", dx=6, fontSize=13, fontWeight="bold", color="#0f172a")
             .encode(x="Skor (z):Q",
                     y=alt.Y("Nama Objek:N", sort="-x"),
                     text=alt.Text("Skor (z):Q", format=".2f")))
    df_ref = pd.DataFrame([
        {"x": batas["layak"],        "Batas": f"Layak  ≥{batas['layak']:g}"},
        {"x": batas["sangat_layak"], "Batas": f"Sangat Layak  ≥{batas['sangat_layak']:g}"},
    ])
    refs = (alt.Chart(df_ref)
            .mark_rule(strokeDash=[5,5], color="#94a3b8", strokeWidth=1.5)
            .encode(x="x:Q", tooltip=["Batas:N"]))
    return ((bars + angka + refs)
            .properties(**_base_props("Peringkat Kelayakan Hunian",
                                       max(300, 55 * len(df_rank))))
            .configure_axis(labelFontSize=12, titleFontSize=12)
            .configure_legend(labelFontSize=12))


def chart_profil(df_rank, inputs) -> alt.Chart:
    rows = []
    for _, row in df_rank.iterrows():
        for v in inputs:
            n = v.naik(float(row[v.nama]))
            q = (1 - n) * 100 if v.arah_baik == "menurun" else n * 100
            rows.append({"Objek": row["Nama Objek"], "Kriteria": v.nama,
                         "Kesesuaian %": round(q, 1),
                         "Nilai asli": f"{row[v.nama]} {v.satuan}"})
    df_n = pd.DataFrame(rows)
    return (alt.Chart(df_n)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(x=alt.X("Kriteria:N", title=None,
                            axis=alt.Axis(labelAngle=-15, labelFontSize=12)),
                    y=alt.Y("Kesesuaian %:Q", scale=alt.Scale(domain=[0,100]),
                            title="Kesesuaian per kriteria  (100 % = terbaik)"),
                    xOffset="Objek:N",
                    color=alt.Color("Objek:N",
                                    legend=alt.Legend(title="Objek", orient="bottom",
                                                      labelFontSize=12)),
                    tooltip=["Objek:N","Kriteria:N","Nilai asli:N","Kesesuaian %:Q"])
            .properties(**_base_props("Profil Kualitas per Kriteria", 310))
            .configure_axis(labelFontSize=12, titleFontSize=12)
            .configure_legend(labelFontSize=12))


def chart_alpha_zi(df_rv, out_var, mode: str) -> alt.Chart:
    col_maka = f"MAKA ({out_var.nama})"
    cs       = alt.Scale(domain=list(out_var.himpunan), range=["#dc2626","#16a34a"])
    if mode == "alpha":
        y     = alt.Y("α-predikat:Q", scale=alt.Scale(domain=[0,1]),
                       title="Kekuatan rule  (α-predikat)")
        title = "α-predikat tiap Rule"
        tt    = ["Rule:N","JIKA:N","α-predikat:Q","zᵢ:Q"]
    else:
        y     = alt.Y("zᵢ:Q",
                       scale=alt.Scale(domain=[out_var.minimum, out_var.maksimum]),
                       title="Nilai tegas zᵢ")
        title = "Nilai tegas zᵢ tiap Rule"
        tt    = ["Rule:N","α-predikat:Q","zᵢ:Q","αᵢ·zᵢ:Q"]
    return (alt.Chart(df_rv)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(x=alt.X("Rule:N", sort=None,
                            axis=alt.Axis(labelFontSize=11)),
                    y=y,
                    color=alt.Color(f"{col_maka}:N", scale=cs,
                                    legend=alt.Legend(title="Konsekuen", orient="bottom",
                                                      labelFontSize=12)),
                    tooltip=tt)
            .properties(**_base_props(title, 250))
            .configure_axis(labelFontSize=12, titleFontSize=12)
            .configure_legend(labelFontSize=12))


# ═══════════════════════════════════════════════════════════════════════
# INIT
# ═══════════════════════════════════════════════════════════════════════
init()
ss          = st.session_state
ss.objek_df = bersihkan(ss.objek_df, ss.inputs)

inputs  = ss.inputs
out_var = ss.output_var
rules   = ss.rules
batas   = ss.batas

df_rank = hitung_semua(ss.objek_df, inputs, out_var, rules, batas)
top     = df_rank.iloc[0] if len(df_rank) > 0 else None
avg_z   = round(df_rank["Skor (z)"].mean(), 2) if len(df_rank) > 0 else 0
jml_lyk = int(df_rank["Kategori"].isin(["Sangat Layak","Layak"]).sum()) if len(df_rank) > 0 else 0


# ═══════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
<div style="display:flex;align-items:center;gap:.7rem;margin-bottom:1.3rem">
  <div style="width:38px;height:38px;border-radius:11px;
              background:linear-gradient(135deg,#1d4ed8,#4f46e5);
              display:flex;align-items:center;justify-content:center;
              font-size:1.15rem;box-shadow:0 4px 12px rgba(29,78,216,.4)">🏙️</div>
  <div>
    <div style="font-size:1.1rem;font-weight:800;color:#f1f5f9;letter-spacing:-.03em">SCBD</div>
    <div style="font-size:.68rem;color:#3b82f6;font-weight:600;letter-spacing:.06em;text-transform:uppercase">
      Sistem Cerdas Berbasis Data
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

    st.markdown("**Template Studi Kasus**")
    tmpl_keys = list(SEMUA_TEMPLATE.keys())
    cur_idx   = tmpl_keys.index(ss.preset_aktif) if ss.preset_aktif in tmpl_keys else 0
    tmpl_sel  = st.selectbox("", tmpl_keys, index=cur_idx, label_visibility="collapsed")
    if st.button("🔄 Muat Template", use_container_width=True):
        muat_preset(tmpl_sel)
        st.rerun()

    st.divider()
    st.markdown("**Judul & Deskripsi**")
    ss.judul     = st.text_input("Judul kasus", value=ss.judul)
    ss.deskripsi = st.text_area("Deskripsi", value=ss.deskripsi, height=70)

    st.divider()
    st.markdown("**Ringkasan Model**")
    mc1, mc2, mc3 = st.columns(3)
    mc1.metric("Kriteria", len(inputs))
    mc2.metric("Rules",    len(rules))
    mc3.metric("Objek",    len(ss.objek_df))

    st.divider()
    st.download_button(
        "⬇️ Unduh Hasil (.csv)",
        data=df_rank.to_csv(index=False).encode("utf-8"),
        file_name="hasil_scbd.csv", mime="text/csv",
        use_container_width=True,
    )

    st.divider()
    st.markdown("""
<div style="font-size:.75rem;line-height:1.9;color:#64748b">
🧮 <b style="color:#94a3b8">Metode:</b> Fuzzy Tsukamoto<br>
📐 <b style="color:#94a3b8">Fungsi:</b> Keanggotaan linear<br>
🔗 <b style="color:#94a3b8">Operator AND:</b> MIN (Zadeh)<br>
⚖️ <b style="color:#94a3b8">Defuzzifikasi:</b> Rata-rata terbobot
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════
# BRAND BAR + HERO
# ═══════════════════════════════════════════════════════════════════════
st.markdown(f"""
<div class="brand-bar">
  <div class="brand-logo">
    <div class="brand-box">🏙️</div>
    <div>
      <div class="brand-name">SCBD</div>
      <div class="brand-tagline">Sistem Cerdas Berbasis Data · SPK Kelayakan Hunian</div>
    </div>
  </div>
  <div class="brand-pill">Fuzzy Tsukamoto</div>
</div>
""", unsafe_allow_html=True)

top_name  = top["Nama Objek"] if top is not None else "-"
top_score = f"{top['Skor (z)']:.2f}" if top is not None else "-"

st.markdown(f"""
<div class="hero">
  <div class="hero-eyebrow">🏙️ &nbsp; Sistem Pendukung Keputusan</div>
  <h1>{ss.judul}</h1>
  <p>{ss.deskripsi}</p>
  <div class="hero-stats">
    <div class="hs"><div class="hs-val">{len(ss.objek_df)}</div><div class="hs-lbl">Objek Hunian</div></div>
    <div class="hs"><div class="hs-val">{len(inputs)}</div><div class="hs-lbl">Kriteria</div></div>
    <div class="hs"><div class="hs-val">{len(rules)}</div><div class="hs-lbl">Basis Aturan</div></div>
    <div class="hs"><div class="hs-val">{jml_lyk}/{len(df_rank)}</div><div class="hs-lbl">Lolos Kelayakan</div></div>
    <div class="hs"><div class="hs-val">{top_score}</div><div class="hs-lbl">Skor Terbaik</div></div>
  </div>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════
# TABS
# ═══════════════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs([
    "📋  Data & Peringkat",
    "🧮  Perhitungan Detail",
    "⚙️  Edit Kriteria & Aturan",
    "📘  Rumus & Panduan",
])


# ═══════════════════════════════════════════════════════════════════════
# TAB 1 — DATA & PERINGKAT
# ═══════════════════════════════════════════════════════════════════════
with tab1:

    # ── Tabel input objek ─────────────────────────────────────────────
    st.markdown('<div class="sh">📝 Daftar Objek Hunian</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sh-sub">'
        '✏️ Klik sel untuk mengganti <b>Nama Objek</b> (mis. Apartemen A, Kost Pak Budi, Villa Harmoni) '
        'atau nilai kriteria. &nbsp;➕ baris baru di bawah. '
        '&nbsp;🗑️ Centang baris → tekan <kbd>Delete</kbd> untuk hapus objek.'
        '</p>',
        unsafe_allow_html=True,
    )

    col_cfg = {
        "Kode":       st.column_config.TextColumn("Kode", width="small", required=True),
        "Nama Objek": st.column_config.TextColumn("Nama Objek / Hunian", width="large", required=True),
    }
    for v in inputs:
        col_cfg[v.nama] = st.column_config.NumberColumn(
            f"{v.nama}  ({v.satuan})",
            min_value=float(v.minimum), max_value=float(v.maksimum), format="%.2f",
            help=f"Rentang: {v.minimum:g} – {v.maksimum:g} {v.satuan}  |  "
                 f"Nilai terbaik: sisi «{v.himpunan_baik}»",
        )

    edited = st.data_editor(
        ss.objek_df, column_config=col_cfg,
        num_rows="dynamic",          # ← bisa tambah DAN hapus baris
        hide_index=True,
        use_container_width=True,
        key="ed_objek",
    )
    cleaned = bersihkan(edited, inputs)
    if not cleaned.equals(ss.objek_df):
        ss.objek_df = cleaned
        st.rerun()

    if len(df_rank) == 0:
        st.warning("Belum ada objek. Tambahkan minimal 1 baris di tabel di atas.")
        st.stop()

    # ── KPI Cards ─────────────────────────────────────────────────────
    warna_top = WARNA.get(top["Kategori"], "#2563eb") if top is not None else "#2563eb"

    st.markdown(f"""
<div class="kpi-row">
  <div class="kpi kpi-indigo">
    <div class="kpi-lbl">🥇 Rekomendasi Terbaik</div>
    <div class="kpi-val">{top["Nama Objek"] if top is not None else "-"}</div>
    <div class="kpi-sub">Kode: {top["Kode"] if top is not None else "-"}</div>
  </div>
  <div class="kpi kpi-blue">
    <div class="kpi-lbl">📈 Skor Tertinggi (z)</div>
    <div class="kpi-val">{top["Skor (z)"]:.2f if top is not None else "-"}</div>
    <div class="kpi-sub">{badge(top["Kategori"]) if top is not None else "-"}</div>
  </div>
  <div class="kpi kpi-green">
    <div class="kpi-lbl">📊 Rata-rata Skor</div>
    <div class="kpi-val">{avg_z:.2f}</div>
    <div class="kpi-sub">dari {len(df_rank)} objek dievaluasi</div>
  </div>
  <div class="kpi kpi-amber">
    <div class="kpi-lbl">✅ Lolos Layak / S.Layak</div>
    <div class="kpi-val">{jml_lyk} / {len(df_rank)}</div>
    <div class="kpi-sub">Ambang batas ≥ {batas["layak"]:g}</div>
  </div>
</div>
""", unsafe_allow_html=True)

    # ── Tabel peringkat ───────────────────────────────────────────────
    st.markdown('<div class="sh">🏆 Tabel Peringkat Kelayakan</div>', unsafe_allow_html=True)
    st.dataframe(
        df_rank, hide_index=True, use_container_width=True,
        column_config={
            "Rank": st.column_config.NumberColumn("Rank", width="small"),
            "Skor (z)": st.column_config.ProgressColumn(
                f"Skor Kelayakan (z)  |  maks {out_var.maksimum:g}",
                min_value=float(out_var.minimum),
                max_value=float(out_var.maksimum),
                format="%.2f",
            ),
        },
    )

    # ── Grafik perbandingan ───────────────────────────────────────────
    st.markdown('<div class="sh">📊 Grafik Perbandingan Skor</div>', unsafe_allow_html=True)
    st.altair_chart(chart_bar_rank(df_rank, out_var, batas), use_container_width=True)

    # ── Grafik profil ─────────────────────────────────────────────────
    st.markdown('<div class="sh">🎯 Profil Kualitas per Kriteria</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sh-sub">100 % = nilai paling menguntungkan pada kriteria tersebut.</p>',
        unsafe_allow_html=True,
    )
    st.altair_chart(chart_profil(df_rank, inputs), use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════
# TAB 2 — PERHITUNGAN DETAIL
# ═══════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="sh">🧮 Perhitungan Fuzzy Tsukamoto — Step by Step</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<p class="sh-sub">Pilih objek atau masukkan nilai sendiri untuk melihat '
        'seluruh proses perhitungan secara transparan.</p>',
        unsafe_allow_html=True,
    )

    sumber = st.radio("Sumber data:", ["Pilih dari daftar objek","Simulasi manual (What-If)"],
                      horizontal=True)
    nilai_uji, label_obj = [], "Simulasi"

    if sumber == "Pilih dari daftar objek" and len(ss.objek_df) > 0:
        nama_list = [f"{r['Kode']}  —  {r['Nama Objek']}" for _, r in ss.objek_df.iterrows()]
        pilihan   = st.selectbox("Pilih objek:", nama_list)
        idx_p     = nama_list.index(pilihan)
        row_p     = ss.objek_df.iloc[idx_p]
        label_obj = row_p["Nama Objek"]
        nilai_uji = [float(row_p[v.nama]) for v in inputs]
        ci = st.columns(len(inputs))
        for c, v, val in zip(ci, inputs, nilai_uji):
            c.metric(v.nama, f"{val:g}", help=v.satuan)
    else:
        st.markdown('<p class="sh-sub">Geser slider → skor diperbarui otomatis.</p>',
                    unsafe_allow_html=True)
        sc = st.columns(min(3, max(1, len(inputs))))
        for i, v in enumerate(inputs):
            default = round((v.minimum + v.maksimum) / 2, 2)
            step    = max(round((v.maksimum - v.minimum) / 100, 4), 0.01)
            val     = sc[i % len(sc)].slider(
                f"{v.nama}  ({v.satuan})",
                float(v.minimum), float(v.maksimum), float(default), float(step),
                key=f"sim_{v.nama}",
            )
            nilai_uji.append(float(val))

    # Hitung
    hasil      = tsukamoto(inputs, out_var, rules, nilai_uji)
    z_akhir    = hasil["z"]
    kat_akhir  = kategori_dinamis(z_akhir, batas)
    warna_k    = WARNA.get(kat_akhir, "#2563eb")
    emoji_k    = EMOJI.get(kat_akhir, "⚪")
    sum_alpha  = sum(h["alpha"] for h in hasil["rules"])
    sum_az     = sum(h["alpha"] * h["z"] for h in hasil["rules"])

    # Result banner
    st.markdown(f"""
<div class="result-banner" style="background:linear-gradient(135deg,{warna_k}ee,{warna_k}aa)">
  <div class="rb-left">
    <div class="rb-label">Hasil Evaluasi  ·  {label_obj}</div>
    <div class="rb-name">{emoji_k}  {kat_akhir}</div>
  </div>
  <div class="rb-score">
    <div class="rb-num">{z_akhir:.2f}</div>
    <div class="rb-unit">Skor {out_var.nama}  /  {out_var.maksimum:g}</div>
  </div>
</div>
""", unsafe_allow_html=True)

    st.divider()

    # ── STEP 1: Fuzzifikasi ───────────────────────────────────────────
    st.markdown("""
<div class="step-row">
  <div class="step-pill">1</div>
  <div class="step-body">
    <h4>Fuzzifikasi — Nilai Crisp → Derajat Keanggotaan μ</h4>
    <p>Setiap nilai input diubah ke derajat keanggotaan menggunakan fungsi linear.
       <b>Menurun:</b> μ = (maks−x)/(maks−min)  ·  <b>Menaik:</b> μ = (x−min)/(maks−min)</p>
  </div>
</div>""", unsafe_allow_html=True)

    baris_f = []
    for var, x_val, d in zip(inputs, nilai_uji, hasil["derajat"]):
        rentang = var.maksimum - var.minimum
        xc      = min(max(x_val, var.minimum), var.maksimum)
        for idx_h, (himp, mu) in enumerate(d.items()):
            if idx_h == 0:
                rumus = f"({var.maksimum:g} − {xc:g}) / ({var.maksimum:g} − {var.minimum:g}) = {mu:.4f}"
            else:
                rumus = f"({xc:g} − {var.minimum:g}) / ({var.maksimum:g} − {var.minimum:g}) = {mu:.4f}"
            baris_f.append({
                "Variabel Input":  f"{var.nama}  (x = {x_val:g} {var.satuan})",
                "Himpunan":        himp,
                "Tipe Kurva":      "📉 Menurun" if idx_h == 0 else "📈 Menaik",
                "Rumus μ(x)":      rumus if rentang > 0 else "0.0000",
                "Derajat μ":       round(mu, 4),
            })
    st.dataframe(pd.DataFrame(baris_f), hide_index=True, use_container_width=True)

    st.markdown("**Grafik Kurva Keanggotaan — satu per variabel:**")
    for var, x_val in zip(inputs, nilai_uji):
        st.altair_chart(chart_input(var, x_val), use_container_width=True)

    st.divider()

    # ── STEP 2 & 3: Evaluasi Rule ─────────────────────────────────────
    col_maka = f"MAKA ({out_var.nama})"
    st.markdown("""
<div class="step-row">
  <div class="step-pill">2</div>
  <div class="step-body">
    <h4>Evaluasi Rule & Inferensi — Operator MIN (Zadeh) → nilai tegas zᵢ</h4>
    <p>α-predikat = MIN dari seluruh μ pada kondisi.
       Nilai tegas zᵢ dihitung dari kurva output monoton untuk setiap konsekuen.</p>
  </div>
</div>""", unsafe_allow_html=True)

    hanya_aktif = st.checkbox("Tampilkan hanya rule yang aktif  (α > 0)", value=False)
    baris_r = []
    for h in hasil["rules"]:
        if hanya_aktif and h["alpha"] <= 0:
            continue
        mu_list = [f"{d[k]:.3f}" for d, k in zip(hasil["derajat"], h["kondisi"])]
        baris_r.append({
            "Rule":            h["rule"],
            "JIKA":            " DAN ".join(h["kondisi"]),
            "μ tiap kondisi":  f"min({', '.join(mu_list)})",
            "α-predikat":      round(h["alpha"], 4),
            col_maka:          h["konsekuen"],
            "zᵢ":              round(h["z"], 2),
            "αᵢ·zᵢ":           round(h["alpha"] * h["z"], 3),
        })
    df_rv = pd.DataFrame(baris_r)
    st.dataframe(df_rv, hide_index=True, use_container_width=True)

    if len(df_rv) > 0:
        st.markdown("**Grafik kekuatan rule (α) dan nilai tegas (zᵢ):**")
        st.altair_chart(chart_alpha_zi(df_rv, out_var, "alpha"), use_container_width=True)
        st.altair_chart(chart_alpha_zi(df_rv, out_var, "zi"),    use_container_width=True)

    st.divider()

    # ── STEP 3: Defuzzifikasi ─────────────────────────────────────────
    st.markdown("""
<div class="step-row">
  <div class="step-pill">3</div>
  <div class="step-body">
    <h4>Defuzzifikasi — Rata-rata Terbobot → Skor Akhir z</h4>
    <p>Skor akhir adalah rata-rata terbobot semua zᵢ dengan bobot α-predikat.</p>
  </div>
</div>""", unsafe_allow_html=True)

    st.latex(
        r"z = \frac{\sum \alpha_i \cdot z_i}{\sum \alpha_i}"
        rf" = \frac{{{sum_az:.4f}}}{{{sum_alpha:.4f}}} = {z_akhir:.2f}"
    )
    st.markdown(f"""
<div class="infobox">
  <b>Σ α = {sum_alpha:.4f}</b>  &nbsp;·&nbsp;  <b>Σ(α·z) = {sum_az:.4f}</b><br>
  Skor akhir &nbsp;<b>z = {z_akhir:.2f}</b>  &nbsp;→&nbsp;
  {badge(kat_akhir)}
</div>
""", unsafe_allow_html=True)

    st.markdown("**Posisi skor akhir pada kurva output:**")
    st.altair_chart(chart_output(out_var, z_akhir, batas), use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════
# TAB 3 — EDIT KRITERIA & ATURAN
# ═══════════════════════════════════════════════════════════════════════
with tab3:

    # ── 3A: Kriteria Input ────────────────────────────────────────────
    st.markdown('<div class="sh">📐 Editor Kriteria / Variabel Input</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sh-sub">Ubah nama, satuan, rentang, label himpunan, dan sisi menguntungkan. '
        'Tambah baris ➕ untuk kriteria baru. Klik <b>Terapkan</b> setelah selesai.</p>',
        unsafe_allow_html=True,
    )

    with st.expander("ℹ️ Panduan kolom Editor Kriteria"):
        st.markdown("""
| Kolom | Penjelasan |
|---|---|
| **Nama Kriteria** | Nama variabel, mis. Jarak, Harga Sewa, Fasilitas, Keamanan |
| **Satuan** | Satuan nilai, mis. km, juta/bln, skor 0-100 |
| **Min / Maks** | Batas bawah dan atas nilai yang mungkin |
| **Label Menurun** | Nama himpunan untuk nilai *kecil* → mis. DEKAT, MURAH, KECIL |
| **Label Menaik** | Nama himpunan untuk nilai *besar* → mis. JAUH, MAHAL, LENGKAP |
| **Sisi Menguntungkan** | `menurun` = nilai kecil lebih baik · `menaik` = nilai besar lebih baik |
""")

    df_krit = pd.DataFrame([{
        "Nama Kriteria":        v.nama,
        "Satuan":               v.satuan,
        "Min":                  float(v.minimum),
        "Maks":                 float(v.maksimum),
        "Label Menurun":        v.himpunan[0],
        "Label Menaik":         v.himpunan[1],
        "Sisi Menguntungkan":   v.arah_baik,
    } for v in inputs])

    edited_krit = st.data_editor(
        df_krit, num_rows="dynamic", hide_index=True, use_container_width=True,
        key="ed_krit",
        column_config={
            "Nama Kriteria":        st.column_config.TextColumn("Nama Kriteria", required=True),
            "Satuan":               st.column_config.TextColumn("Satuan", required=True),
            "Min":                  st.column_config.NumberColumn("Min", format="%.2f", required=True),
            "Maks":                 st.column_config.NumberColumn("Maks", format="%.2f", required=True),
            "Label Menurun":        st.column_config.TextColumn("Label Menurun", required=True,
                                        help="Nilai kecil = sisi ini. Contoh: DEKAT, MURAH, KECIL"),
            "Label Menaik":         st.column_config.TextColumn("Label Menaik", required=True,
                                        help="Nilai besar = sisi ini. Contoh: JAUH, MAHAL, LENGKAP"),
            "Sisi Menguntungkan":   st.column_config.SelectboxColumn(
                "Sisi Menguntungkan", options=["menurun", "menaik"], required=True,
                help="'menurun' = nilai kecil lebih baik (Harga MURAH, Jarak DEKAT). "
                     "'menaik' = nilai besar lebih baik (Fasilitas LENGKAP)."),
        },
    )

    if len(edited_krit) > 5:
        st.warning(f"⚠️ {len(edited_krit)} kriteria → {2**len(edited_krit)} rule. "
                   "Disarankan 2–5 kriteria agar lebih mudah dipahami.")

    if st.button("💾 Terapkan Perubahan Kriteria", type="primary"):
        valid, new_inputs, seen = True, [], set()
        if len(edited_krit) == 0:
            st.error("Minimal harus ada 1 kriteria.")
            valid = False
        for idx, row in edited_krit.iterrows():
            nama = str(row["Nama Kriteria"]).strip() if not pd.isna(row["Nama Kriteria"]) else f"K{idx+1}"
            sat  = str(row["Satuan"]).strip()        if not pd.isna(row["Satuan"])         else "skor"
            mn   = 0.0   if pd.isna(row["Min"])  else float(row["Min"])
            mx   = 100.0 if pd.isna(row["Maks"]) else float(row["Maks"])
            h0   = str(row["Label Menurun"]).strip().upper() if not pd.isna(row["Label Menurun"]) else "RENDAH"
            h1   = str(row["Label Menaik"]).strip().upper()  if not pd.isna(row["Label Menaik"])  else "TINGGI"
            arah = row["Sisi Menguntungkan"] if row["Sisi Menguntungkan"] in ("menurun","menaik") else "menurun"
            if not nama or nama in seen:
                st.error(f"Nama kriteria '{nama}' kosong atau duplikat."); valid=False; break
            if mx <= mn:
                st.error(f"'{nama}': Maks ({mx}) harus lebih besar dari Min ({mn})."); valid=False; break
            if h0 == h1:
                st.error(f"'{nama}': Label Menurun dan Menaik tidak boleh sama."); valid=False; break
            seen.add(nama)
            new_inputs.append(Variabel(nama, sat, mn, mx, (h0, h1), arah))
        if valid:
            old_df    = ss.objek_df.copy()
            old_names = [v.nama for v in inputs]
            if len(new_inputs) == len(old_names):
                rmap = {o: n.nama for o, n in zip(old_names, new_inputs) if o != n.nama}
                old_df = old_df.rename(columns=rmap)
            ss.inputs     = new_inputs
            ss.objek_df   = bersihkan(old_df, new_inputs)
            ss.min_baik   = max(1, len(new_inputs) // 2 + 1)
            ss.rules      = buat_rules_otomatis(new_inputs, ss.output_var, ss.min_baik)
            st.success(f"✅ Berhasil! {len(new_inputs)} kriteria, "
                       f"{len(ss.rules)} rules dibuat otomatis.")
            st.rerun()

    st.divider()

    # ── 3B: Output & Kategori ─────────────────────────────────────────
    st.markdown('<div class="sh">🎯 Variabel Output & Ambang Batas Kategori</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<p class="sh-sub">Ubah nama, satuan, rentang variabel output '
        'dan ambang batas untuk tiap kategori kelayakan.</p>',
        unsafe_allow_html=True,
    )

    with st.form("form_output"):
        fc1, fc2 = st.columns(2)
        o_nama = fc1.text_input("Nama variabel output", value=out_var.nama)
        o_sat  = fc2.text_input("Satuan output",        value=out_var.satuan)

        fc3, fc4 = st.columns(2)
        o_min = fc3.number_input("Minimum output", value=float(out_var.minimum))
        o_max = fc4.number_input("Maksimum output", value=float(out_var.maksimum))

        fc5, fc6 = st.columns(2)
        o_h0 = fc5.text_input("Label himpunan Menurun (nilai kecil)", value=out_var.himpunan[0])
        o_h1 = fc6.text_input("Label himpunan Menaik  (nilai besar)", value=out_var.himpunan[1])

        st.markdown("**Ambang batas kategori kelayakan:**")
        fc7, fc8, fc9 = st.columns(3)
        th_sl = fc7.number_input("🟢 Sangat Layak  (z ≥ ...)", value=float(batas["sangat_layak"]))
        th_l  = fc8.number_input("🔵 Layak         (z ≥ ...)", value=float(batas["layak"]))
        th_kl = fc9.number_input("🟡 Kurang Layak  (z ≥ ...)", value=float(batas["kurang_layak"]))
        st.caption(f"🔴 Tidak Layak = z < {th_kl:g}")

        if st.form_submit_button("💾 Simpan Output & Kategori", use_container_width=True):
            if o_max <= o_min:
                st.error("Maksimum harus lebih besar dari Minimum.")
            elif o_h0.strip().upper() == o_h1.strip().upper():
                st.error("Label himpunan tidak boleh sama.")
            elif not (th_sl > th_l > th_kl):
                st.error("Urutan harus: Sangat Layak > Layak > Kurang Layak.")
            else:
                old_h0, old_h1 = out_var.himpunan
                nh0, nh1       = o_h0.strip().upper(), o_h1.strip().upper()
                ss.output_var  = Variabel(
                    o_nama.strip(), o_sat.strip(), float(o_min), float(o_max),
                    (nh0, nh1), "menaik",
                )
                ss.rules = [(kond, nh1 if kons == old_h1 else nh0)
                             for kond, kons in ss.rules]
                ss.batas = {
                    "sangat_layak": float(th_sl),
                    "layak":        float(th_l),
                    "kurang_layak": float(th_kl),
                }
                st.success("✅ Output & kategori berhasil disimpan!")
                st.rerun()

    st.divider()

    # ── 3C: Basis Aturan ──────────────────────────────────────────────
    st.markdown(f'<div class="sh">📜 Basis Aturan Fuzzy &nbsp;'
                f'<span style="font-size:.85rem;color:#2563eb;font-weight:600">'
                f'({len(rules)} rules)</span></div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sh-sub">Kolom <b>MAKA</b> bisa diubah manual. '
        'Gunakan slider + tombol ⚡ untuk generate ulang secara otomatis.</p>',
        unsafe_allow_html=True,
    )

    gb1, gb2 = st.columns([2.2, 1])
    mb_ui = gb1.slider(
        f"Minimal kondisi baik agar output → {out_var.himpunan[1]}",
        1, max(1, len(inputs)),
        value=min(ss.get("min_baik", len(inputs) // 2 + 1), max(1, len(inputs))),
        help="Contoh nilai 2: jika ≥2 dari 3 kondisi berada di sisi menguntungkan → output TINGGI/BAIK.",
    )
    if gb2.button("⚡ Generate Ulang", use_container_width=True):
        ss.min_baik = mb_ui
        ss.rules    = buat_rules_otomatis(inputs, out_var, mb_ui)
        st.rerun()

    df_re = pd.DataFrame([
        {"Rule": f"R{i}", "JIKA": " DAN ".join(k), "MAKA": c}
        for i, (k, c) in enumerate(rules, 1)
    ])
    edited_re = st.data_editor(
        df_re, hide_index=True, use_container_width=True,
        height=min(400, 44 + 36 * len(rules)),
        disabled=["Rule", "JIKA"], key="ed_rules",
        column_config={
            "Rule": st.column_config.TextColumn("Rule", width="small"),
            "JIKA": st.column_config.TextColumn("JIKA (Kondisi)"),
            "MAKA": st.column_config.SelectboxColumn(
                f"MAKA — {out_var.nama}",
                options=list(out_var.himpunan), required=True,
            ),
        },
    )
    new_rules = [(rules[i][0], edited_re.iloc[i]["MAKA"]) for i in range(len(rules))]
    if new_rules != ss.rules:
        ss.rules = new_rules
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════
# TAB 4 — RUMUS & PANDUAN
# ═══════════════════════════════════════════════════════════════════════
with tab4:

    col_r, col_p = st.columns([1.1, 1])

    with col_r:
        st.markdown('<div class="sh">📐 Rumus Metode Fuzzy Tsukamoto</div>',
                    unsafe_allow_html=True)
        h0, h1 = out_var.himpunan

        st.markdown("#### 1. Fuzzifikasi — Fungsi Keanggotaan Linear")
        st.markdown(f"**Kurva Menaik** (himpunan `{h1}`):")
        st.latex(r"\mu_{menaik}(x) = \frac{x - \min}{\max - \min}")
        st.markdown(f"**Kurva Menurun** (himpunan `{h0}`):")
        st.latex(r"\mu_{menurun}(x) = 1 - \mu_{menaik}(x) = \frac{\max - x}{\max - \min}")

        st.markdown("#### 2. Evaluasi Rule — AND Zadeh (Minimum)")
        st.latex(r"\alpha_i = \min\!\left(\mu_1,\;\mu_2,\;\dots,\;\mu_n\right)")

        st.markdown("#### 3. Inferensi — Nilai Tegas zᵢ")
        st.markdown(f"Jika konsekuen **Menaik** (`{h1}`):")
        st.latex(r"z_i = \min_{out} + \alpha_i \cdot (\max_{out} - \min_{out})")
        st.markdown(f"Jika konsekuen **Menurun** (`{h0}`):")
        st.latex(r"z_i = \max_{out} - \alpha_i \cdot (\max_{out} - \min_{out})")

        st.markdown("#### 4. Defuzzifikasi — Rata-rata Terbobot")
        st.latex(r"z = \frac{\displaystyle\sum_{i=1}^{R} \alpha_i \cdot z_i}"
                 r"{\displaystyle\sum_{i=1}^{R} \alpha_i}")

    with col_p:
        st.markdown('<div class="sh">📋 Variabel & Himpunan Aktif</div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame([{
            "Variabel":    v.nama,
            "Tipe":        "Input" if v in inputs else "Output",
            "Rentang":     f"{v.minimum:g} – {v.maksimum:g} {v.satuan}",
            "Himpunan ↓":  v.himpunan[0],
            "Himpunan ↑":  v.himpunan[1],
            "Sisi Baik":   v.himpunan_baik if v in inputs else out_var.himpunan[1],
        } for v in inputs + [out_var]]), hide_index=True, use_container_width=True)

        st.markdown('<div class="sh">📋 Basis Aturan Aktif</div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame([{
            "Rule": f"R{i}",
            "JIKA": " DAN ".join(f"{v.nama}={k}" for v, k in zip(inputs, kond)),
            f"MAKA {out_var.nama}": kons,
        } for i, (kond, kons) in enumerate(rules, 1)]),
            hide_index=True, use_container_width=True)

    st.divider()

    # ── Panduan ───────────────────────────────────────────────────────
    st.markdown('<div class="sh">📖 Panduan Penggunaan</div>', unsafe_allow_html=True)
    st.markdown("""
<table class="guide-tbl">
<tr><th>Saya ingin…</th><th>Caranya</th></tr>
<tr><td>Ganti nama objek (Apt A, Kost B, Villa C…)</td>
    <td>Tab <b>Data & Peringkat</b> → klik kolom <code>Nama Objek</code></td></tr>
<tr><td>Ubah nilai kriteria per objek</td>
    <td>Tab <b>Data & Peringkat</b> → klik sel angka</td></tr>
<tr><td>Tambah objek baru</td>
    <td>Tab <b>Data & Peringkat</b> → klik <b>➕</b> di baris paling bawah tabel</td></tr>
<tr><td>Hapus objek (mis. Apartemen A)</td>
    <td>Tab <b>Data & Peringkat</b> → <b>centang checkbox</b> di kiri baris → tekan <kbd>Delete</kbd></td></tr>
<tr><td>Lihat semua perhitungan langkah demi langkah</td>
    <td>Tab <b>Perhitungan Detail</b> → pilih objek dari dropdown</td></tr>
<tr><td>Coba simulasi nilai berbeda (What-If)</td>
    <td>Tab <b>Perhitungan Detail</b> → pilih <b>Simulasi manual</b></td></tr>
<tr><td>Tambah kriteria baru (mis. Keamanan, Luas Unit)</td>
    <td>Tab <b>Edit Kriteria</b> → klik <b>➕</b> di tabel kriteria → <b>Terapkan</b></td></tr>
<tr><td>Ubah label himpunan (DEKAT/JAUH, MURAH/MAHAL…)</td>
    <td>Tab <b>Edit Kriteria</b> → kolom <code>Label Menurun / Label Menaik</code></td></tr>
<tr><td>Ubah ambang batas (Layak ≥ 50 → 60)</td>
    <td>Tab <b>Edit Kriteria</b> → bagian <b>Output & Kategori</b></td></tr>
<tr><td>Edit rule fuzzy secara manual</td>
    <td>Tab <b>Edit Kriteria</b> → kolom <code>MAKA</code> di tabel rules</td></tr>
<tr><td>Ganti template (Kos / Apartemen / Rumah)</td>
    <td>Sidebar kiri → <b>Template Studi Kasus</b> → <b>Muat Template</b></td></tr>
<tr><td>Mulai studi kasus dari nol</td>
    <td>Sidebar kiri → pilih <code>✏️ Kustom (Isi Sendiri)</code></td></tr>
<tr><td>Unduh hasil ke CSV / Excel</td>
    <td>Sidebar kiri → <b>Unduh Hasil (.csv)</b></td></tr>
</table>
""", unsafe_allow_html=True)
