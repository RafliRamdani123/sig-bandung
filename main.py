"""
===================================================
PROJECT SIG - PEMETAAN KEPADATAN PENDUDUK BANDUNG
Mata Kuliah: Sistem Informasi Geografis
===================================================
Deskripsi:
    Script ini menghasilkan peta choropleth interaktif
    kepadatan penduduk per kecamatan di Kota Bandung
    menggunakan data GeoJSON administrasi dan data
    kependudukan BPS (simulasi).

Output:
    output/peta_kepadatan_bandung.html  → peta interaktif
"""

import pandas as pd
import geopandas as gpd
import folium
from folium.features import GeoJsonTooltip, GeoJsonPopup
import json
import requests
import os

# ─────────────────────────────────────────
# 1. LOAD DATA
# ─────────────────────────────────────────

print("📦 Memuat data...")

# Load GeoJSON dari GitHub
GEOJSON_URL = (
    "data/3273-kota-bandung-level-kecamatan.json"
)

try:
    gdf = gpd.read_file(GEOJSON_URL)
    print(f"  ✅ GeoJSON berhasil dimuat: {len(gdf)} kecamatan")
except Exception as e:
    print(f"  ❌ Gagal memuat GeoJSON online: {e}")
    print("  💡 Pastikan koneksi internet aktif atau unduh file GeoJSON secara manual.")
    exit(1)

# Load data kependudukan
CSV_PATH = os.path.join(os.path.dirname(__file__), "data/data_kependudukan.csv")
df_penduduk = pd.read_csv(CSV_PATH)
print(f"  ✅ Data penduduk dimuat: {len(df_penduduk)} kecamatan")

# ─────────────────────────────────────────
# 2. EKSPLORASI & PREPROCESSING
# ─────────────────────────────────────────

print("\n🔍 Eksplorasi data GeoJSON...")
print(f"  Kolom GeoJSON  : {list(gdf.columns)}")
print(f"  CRS            : {gdf.crs}")
print(f"  Tipe geometri  : {gdf.geom_type.unique()}")

# Normalisasi nama kecamatan untuk join
def normalize(text):
    return (str(text)
            .upper()
            .strip()
            .replace("KEC. ", "")
            .replace("KECAMATAN ", ""))

# Cari kolom nama kecamatan di GeoJSON
nama_col = None
for col in gdf.columns:
    if any(k in col.lower() for k in ["name", "nama", "kecamatan", "wlnm"]):
        nama_col = col
        print(f"  Kolom nama kecamatan ditemukan: '{nama_col}'")
        break

if nama_col is None:
    nama_col = gdf.columns[0]
    print(f"  ⚠️  Kolom nama tidak terdeteksi, pakai: '{nama_col}'")

gdf["nama_key"] = gdf[nama_col].apply(normalize)
df_penduduk["nama_key"] = df_penduduk["kecamatan"].apply(normalize)

# ─────────────────────────────────────────
# 3. MERGE DATA
# ─────────────────────────────────────────

print("\n🔗 Menggabungkan GeoJSON dengan data penduduk...")
gdf_merged = gdf.merge(df_penduduk, on="nama_key", how="left")

# Cek kecamatan yang tidak ter-merge
missing = gdf_merged[gdf_merged["jumlah_penduduk"].isna()][nama_col].tolist()
if missing:
    print(f"  ⚠️  {len(missing)} kecamatan tidak cocok: {missing}")
else:
    print(f"  ✅ Semua {len(gdf_merged)} kecamatan berhasil digabungkan")

# Isi nilai kosong jika ada
gdf_merged["kepadatan"] = gdf_merged["kepadatan"].fillna(0)
gdf_merged["jumlah_penduduk"] = gdf_merged["jumlah_penduduk"].fillna(0)

# ─────────────────────────────────────────
# 4. ANALISIS STATISTIK
# ─────────────────────────────────────────

print("\n📊 Statistik Kepadatan Penduduk (jiwa/km²):")
stats = gdf_merged["kepadatan"].describe()
print(f"  Rata-rata  : {stats['mean']:,.0f}")
print(f"  Tertinggi  : {stats['max']:,.0f} ({gdf_merged.loc[gdf_merged['kepadatan'].idxmax(), 'kecamatan']})")
print(f"  Terendah   : {stats['min']:,.0f} ({gdf_merged.loc[gdf_merged['kepadatan'].idxmin(), 'kecamatan']})")
print(f"  Total Penduduk Kota Bandung: {gdf_merged['jumlah_penduduk'].sum():,.0f} jiwa")

# ─────────────────────────────────────────
# 5. BUAT PETA CHOROPLETH INTERAKTIF
# ─────────────────────────────────────────

print("\n🗺️  Membuat peta interaktif...")

# Titik tengah Kota Bandung
BANDUNG_CENTER = [-6.9175, 107.6191]

# Inisialisasi peta dasar
m = folium.Map(
    location=BANDUNG_CENTER,
    zoom_start=12,
    tiles=None
)

# Tambah tile layers
folium.TileLayer("CartoDB positron", name="Peta Terang", control=True).add_to(m)
folium.TileLayer("CartoDB dark_matter", name="Peta Gelap", control=True).add_to(m)
folium.TileLayer("OpenStreetMap", name="OpenStreetMap", control=True).add_to(m)

# Choropleth layer — kepadatan penduduk
choropleth = folium.Choropleth(
    geo_data=gdf_merged.__geo_interface__,
    name="Kepadatan Penduduk",
    data=gdf_merged,
    columns=["kecamatan", "kepadatan"],
    key_on="feature.properties.kecamatan",
    fill_color="YlOrRd",
    fill_opacity=0.75,
    line_opacity=0.4,
    legend_name="Kepadatan Penduduk (jiwa/km²)",
    highlight=True,
    nan_fill_color="lightgray",
).add_to(m)

# Tooltip interaktif saat hover
tooltip = GeoJsonTooltip(
    fields=["kecamatan", "jumlah_penduduk", "kepadatan", "luas_km2"],
    aliases=["🏘️ Kecamatan", "👥 Jumlah Penduduk", "📊 Kepadatan (jiwa/km²)", "📐 Luas (km²)"],
    localize=True,
    sticky=True,
    style="""
        background-color: white;
        border: 2px solid #e74c3c;
        border-radius: 6px;
        font-family: Arial, sans-serif;
        font-size: 13px;
        padding: 8px;
    """,
)

# Popup detail saat klik
popup = GeoJsonPopup(
    fields=["kecamatan", "jumlah_penduduk", "kepadatan", "luas_km2",
            "pria", "wanita", "rumah_tangga", "usia_0_14", "usia_15_64", "usia_65_plus"],
    aliases=["Kecamatan", "Jumlah Penduduk", "Kepadatan (jiwa/km²)", "Luas (km²)",
             "Penduduk Pria", "Penduduk Wanita", "Jumlah Rumah Tangga",
             "Usia 0–14", "Usia 15–64", "Usia 65+"],
    localize=True,
    max_width=300,
)

# GeoJSON layer dengan tooltip + popup
folium.GeoJson(
    gdf_merged.__geo_interface__,
    name="Detail Kecamatan",
    style_function=lambda x: {
        "fillColor": "transparent",
        "color": "#333",
        "weight": 1,
    },
    highlight_function=lambda x: {
        "weight": 3,
        "color": "#e74c3c",
        "fillOpacity": 0.1,
    },
    tooltip=tooltip,
    popup=popup,
).add_to(m)

# Marker untuk 5 kecamatan terpadat
top5 = gdf_merged.nlargest(5, "kepadatan")
for _, row in top5.iterrows():
    centroid = row.geometry.centroid
    folium.Marker(
        location=[centroid.y, centroid.x],
        popup=folium.Popup(
            f"<b>🏆 Top Terpadat</b><br>"
            f"<b>{row['kecamatan']}</b><br>"
            f"Kepadatan: {row['kepadatan']:,} jiwa/km²<br>"
            f"Penduduk: {int(row['jumlah_penduduk']):,} jiwa",
            max_width=200,
        ),
        icon=folium.Icon(color="red", icon="star", prefix="fa"),
        tooltip=f"⭐ {row['kecamatan']}",
    ).add_to(m)

# Layer control
folium.LayerControl(position="topright", collapsed=False).add_to(m)

# Judul peta
title_html = """
<div style="
    position: fixed;
    top: 12px; left: 55px;
    z-index: 1000;
    background: white;
    padding: 10px 16px;
    border-radius: 8px;
    border-left: 5px solid #e74c3c;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    font-family: Arial, sans-serif;
">
    <h4 style="margin:0; color:#333;">🗺️ Peta Kepadatan Penduduk</h4>
    <p style="margin:2px 0 0 0; color:#777; font-size:12px;">Kota Bandung — Per Kecamatan (2024)</p>
</div>
"""
m.get_root().html.add_child(folium.Element(title_html))

# ─────────────────────────────────────────
# 6. SIMPAN OUTPUT
# ─────────────────────────────────────────

os.makedirs("output", exist_ok=True)
output_path = "output/peta_kepadatan_bandung.html"
m.save(output_path)

print(f"\n✅ Peta berhasil disimpan: {output_path}")
print("   Buka file tersebut di browser untuk melihat hasilnya.")
print("\n🎉 Project selesai!")
