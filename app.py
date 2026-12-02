import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="SIM Kopi Arabika | Sumatera Utara",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Tema visual: hijau hutan, krem, dan cokelat kopi.
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: #f5f1e8; color: #20382d; }
    [data-testid="stHeader"] { background: rgba(245,241,232,0.92); }
    h1, h2, h3 { color: #20382d; }
    h1 { font-family: 'Playfair Display', serif !important; }
    .hero {
        background: linear-gradient(115deg, #173d2d 0%, #28533c 65%, #87633d 100%);
        color: #fffaf0; padding: 2.2rem 2.4rem; border-radius: 22px;
        margin: .5rem 0 1.5rem 0;
    }
    .hero small { letter-spacing: .16em; color: #d9c79e; font-weight: 700; }
    .hero h1 { color: #fffaf0 !important; font-size: clamp(2rem, 4vw, 3.5rem); margin: .5rem 0; }
    .hero p { color: #f0e9d9; max-width: 760px; }
    .metric {
        background: #fffdf8; border: 1px solid #e7dfcf; border-radius: 16px;
        padding: 1rem 1.1rem; min-height: 115px;
    }
    .metric-label { color: #657466; font-size: .86rem; }
    .metric-value { color: #214832; font-size: 1.8rem; font-weight: 800; margin-top: .3rem; }
    .metric-foot { color: #8b806d; font-size: .75rem; margin-top: .15rem; }
    .section-kicker { color: #987447; font-size: .75rem; font-weight: 800; letter-spacing: .15em; }
    .note {
        background: #eee7d8; border-left: 4px solid #987447; padding: .9rem 1rem;
        border-radius: 8px; color: #4b594d; font-size: .9rem;
    }
    div[data-testid="stDataFrame"] { background: #fffdf8; border-radius: 12px; }
    </style>
    """,
    unsafe_allow_html=True,
)

DATA_FILE = Path(__file__).with_name("data.json")

@st.cache_data
def load_data():
    if not DATA_FILE.exists():
        raise FileNotFoundError("File data.json tidak ditemukan. Letakkan data.json satu folder dengan app.py.")
    with DATA_FILE.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    rows = payload.get("data", [])
    metadata = payload.get("metadata", {})
    df = pd.DataFrame(rows)

    expected = [
        "kabupaten", "kecamatan", "level_data", "tahun",
        "luas_total_ha", "luas_tm_ha", "produksi_ton", "sumber_data"
    ]
    for col in expected:
        if col not in df.columns:
            df[col] = None

    for col in ["tahun", "luas_total_ha", "luas_tm_ha", "produksi_ton"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df, metadata

def number_id(value, decimals=0):
    if pd.isna(value):
        return "—"
    formatted = f"{value:,.{decimals}f}"
    return formatted.replace(",", "X").replace(".", ",").replace("X", ".")

st.sidebar.markdown("## ☕ SIM KOPI")
st.sidebar.caption("Sistem Informasi Kopi Arabika Sumatera Utara")
st.sidebar.markdown("---")
st.sidebar.markdown("**Filter data wilayah**")

try:
    df_all, metadata = load_data()
except Exception as exc:
    st.error(f"Gagal membaca data: {exc}")
    st.stop()

if df_all.empty:
    st.warning("Belum ada baris data di data.json.")
    st.stop()

levels = ["Semua"] + sorted(df_all["level_data"].dropna().astype(str).unique().tolist())
selected_level = st.sidebar.selectbox("Tingkat wilayah", levels)

years = sorted(df_all["tahun"].dropna().astype(int).unique().tolist())
selected_years = st.sidebar.multiselect("Tahun data", years, default=years)

search_text = st.sidebar.text_input("Cari kabupaten/kecamatan", placeholder="Ketik nama wilayah...")
filtered = df_all.copy()

if selected_level != "Semua":
    filtered = filtered[filtered["level_data"].astype(str) == selected_level]
if selected_years:
    filtered = filtered[filtered["tahun"].isin(selected_years)]
if search_text:
    mask = (
        filtered["kabupaten"].fillna("").astype(str).str.contains(search_text, case=False, na=False)
        | filtered["kecamatan"].fillna("").astype(str).str.contains(search_text, case=False, na=False)
    )
    filtered = filtered[mask]

# Ringkasan utama dihitung dari data kabupaten agar tidak menjumlahkan
# data kabupaten dan kecamatan sekaligus.
summary = df_all[df_all["level_data"].astype(str).str.upper() == "KABUPATEN"].copy()
if selected_years:
    summary = summary[summary["tahun"].isin(selected_years)]
if summary.empty:
    summary = filtered.copy()

total_area = summary["luas_total_ha"].sum(min_count=1)
total_tm = summary["luas_tm_ha"].sum(min_count=1)
total_prod = summary["produksi_ton"].sum(min_count=1)
region_count = summary["kabupaten"].nunique()

st.markdown(
    """
    <div class="hero">
      <small>SISTEM INFORMASI KOMODITAS PERKEBUNAN</small>
      <h1>Jejak Arabika<br>Sumatera Utara.</h1>
      <p>Dashboard informasi luas areal, luas tanaman menghasilkan, dan produksi kopi Arabika
      berdasarkan data wilayah dan tahun yang tersedia.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="section-kicker">GAMBARAN UMUM · DATA KABUPATEN</div>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
metrics = [
    (c1, "Luas tanaman total", number_id(total_area), "ha"),
    (c2, "Luas tanaman menghasilkan", number_id(total_tm), "ha · tanaman menghasilkan"),
    (c3, "Total produksi", number_id(total_prod), "ton"),
    (c4, "Kabupaten ditampilkan", number_id(region_count), "wilayah"),
]
for col, label, value, foot in metrics:
    with col:
        st.markdown(
            f'<div class="metric"><div class="metric-label">{label}</div>'
            f'<div class="metric-value">{value}</div><div class="metric-foot">{foot}</div></div>',
            unsafe_allow_html=True,
        )

st.write("")
st.markdown('<div class="section-kicker">VISUALISASI DATA</div>', unsafe_allow_html=True)
st.header("Melihat angka, memahami potensi.")

chart_df = filtered.copy()
chart_df = chart_df[chart_df["level_data"].astype(str).str.upper() == "KABUPATEN"]
chart_df = chart_df.dropna(subset=["produksi_ton", "kabupaten"])
chart_df = chart_df.sort_values("produksi_ton", ascending=False)

if chart_df.empty:
    st.info("Tidak ada data kabupaten untuk kombinasi filter yang dipilih. Ubah filter di panel kiri.")
else:
    left, right = st.columns([1.25, 1])
    with left:
        fig_prod = px.bar(
            chart_df, x="kabupaten", y="produksi_ton",
            labels={"kabupaten": "Kabupaten", "produksi_ton": "Produksi (ton)"},
            title="Peringkat produksi kopi Arabika",
            text_auto=".0f",
        )
        fig_prod.update_traces(marker_color="#315b40", textposition="outside")
        fig_prod.update_layout(
            plot_bgcolor="#fffdf8", paper_bgcolor="#fffdf8",
            font_color="#263d30", margin=dict(l=15, r=15, t=55, b=15),
            xaxis_title="", yaxis_title="Produksi (ton)"
        )
        st.plotly_chart(fig_prod, use_container_width=True)

    with right:
        area_df = chart_df.melt(
            id_vars=["kabupaten"],
            value_vars=["luas_total_ha", "luas_tm_ha"],
            var_name="jenis_luas", value_name="luas_ha"
        )
        area_df["jenis_luas"] = area_df["jenis_luas"].map({
            "luas_total_ha": "Luas total", "luas_tm_ha": "Luas TM"
        })
        fig_area = px.bar(
            area_df, x="kabupaten", y="luas_ha", color="jenis_luas", barmode="group",
            labels={"kabupaten": "Kabupaten", "luas_ha": "Luas (ha)", "jenis_luas": "Kategori"},
            title="Perbandingan luas tanaman",
            color_discrete_map={"Luas total": "#315b40", "Luas TM": "#c49a55"},
        )
        fig_area.update_layout(
            plot_bgcolor="#fffdf8", paper_bgcolor="#fffdf8",
            font_color="#263d30", margin=dict(l=15, r=15, t=55, b=15),
            xaxis_title=""
        )
        st.plotly_chart(fig_area, use_container_width=True)

    left2, right2 = st.columns([1, 1])
    with left2:
        fig_share = px.pie(
            chart_df, names="kabupaten", values="produksi_ton",
            hole=.62, title="Kontribusi produksi per kabupaten"
        )
        fig_share.update_layout(
            plot_bgcolor="#fffdf8", paper_bgcolor="#fffdf8",
            font_color="#263d30", margin=dict(l=10, r=10, t=55, b=10)
        )
        st.plotly_chart(fig_share, use_container_width=True)
    with right2:
        leader = chart_df.iloc[0]
        st.markdown("### Insight utama")
        st.markdown(
            f"**{leader['kabupaten']}** memiliki angka produksi tertinggi pada data yang sedang ditampilkan, "
            f"yaitu **{number_id(leader['produksi_ton'])} ton**."
        )
        st.caption("Insight dihitung otomatis dari baris data kabupaten yang lolos filter.")

st.write("")
st.markdown('<div class="section-kicker">DATA WILAYAH</div>', unsafe_allow_html=True)
st.header("Angka di balik cerita.")
st.caption("Cari kabupaten atau kecamatan, lalu gunakan filter tingkat wilayah dan tahun pada panel kiri.")

display = filtered.copy()
display["wilayah"] = display.apply(
    lambda r: str(r["kecamatan"]) if pd.notna(r["kecamatan"]) else str(r["kabupaten"]), axis=1
)
display = display.rename(columns={
    "level_data": "Tingkat",
    "tahun": "Tahun",
    "luas_total_ha": "Luas total (ha)",
    "luas_tm_ha": "Luas TM (ha)",
    "produksi_ton": "Produksi (ton)",
})
columns = ["wilayah", "Tingkat", "Tahun", "Luas total (ha)", "Luas TM (ha)", "Produksi (ton)", "sumber_data"]
columns = [c for c in columns if c in display.columns]
st.dataframe(
    display[columns].rename(columns={"wilayah": "Wilayah", "sumber_data": "Sumber data"}),
    use_container_width=True, hide_index=True
)
st.caption(f"Menampilkan {len(display)} baris data.")

source = metadata.get("sumber", "Sumber belum dicantumkan pada metadata data.json.")
note = metadata.get("catatan", "Periksa tahun dan sumber setiap baris sebelum membandingkan data.")
st.markdown(
    f'<div class="note"><b>Sumber data:</b> {source}<br><b>Catatan:</b> {note}</div>',
    unsafe_allow_html=True,
)
st.markdown(
    "<div style='text-align:center;color:#827966;padding:1.5rem 0 0.5rem'>"
    "SIM · KOPI SUMATERA UTARA | Dashboard statistik pembelajaran</div>",
    unsafe_allow_html=True,
)
