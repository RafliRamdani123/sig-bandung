# 🗺️ Project SIG — Pemetaan Kepadatan Penduduk Kota Bandung
# 🗺️ Project SIG — Pemetaan & Analisis Kepadatan Penduduk Kota Bandung
**NAMA:** RAFLI RAMDANI SULAEMAN
**NIM:**  362379013
**Sumber Data:** BPS Kota Bandung (2017–2025) + GeoJSON github.com/tryfatur/
**Mata Kuliah:** Sistem Informasi Geografis  
**Deskripsi:** Visualisasi dan analisis spasial kepadatan penduduk per kecamatan di Kota Bandung

---

## 📁 Struktur Project

```
sig-bandung/
├── data/
│   └── data_kependudukan.csv       ← Data kependudukan per kecamatan
├── notebook/
│   └── analisis_kepadatan_bandung.ipynb  ← Jupyter Notebook lengkap
├── output/                         ← Hasil output (dibuat saat run)
│   ├── peta_kepadatan_bandung.html ← Peta interaktif
│   ├── bar_kepadatan.png
│   ├── choropleth_statis.png
│   └── pie_komposisi_usia.png
├── main.py                         ← Script utama
├── requirements.txt
└── README.md
```

---

## ⚙️ Instalasi

```bash
pip install -r requirements.txt
```

---

## 🚀 Cara Menjalankan

### Opsi 1 — Script Python
```bash
cd sig-bandung
python main.py
```

### Opsi 2 — Jupyter Notebook (direkomendasikan untuk presentasi)
```bash
cd sig-bandung
jupyter notebook notebook/analisis_kepadatan_bandung.ipynb
```

---

## 📊 Output yang Dihasilkan

| File | Deskripsi |
|---|---|
| `peta_kepadatan_bandung.html` | Peta interaktif — buka di browser |
| `bar_kepadatan.png` | Bar chart kepadatan per kecamatan |
| `choropleth_statis.png` | Peta warna statis (kepadatan & jumlah penduduk) |
| `pie_komposisi_usia.png` | Komposisi usia penduduk |

---

## 🔗 Sumber Data

- **GeoJSON Batas Administrasi:** [github.com/tryfatur/geojson-bandung](https://github.com/tryfatur/geojson-bandung)
- **Data Kependudukan:** Simulasi berdasarkan pola data BPS Kota Bandung

---

## 🛠️ Stack Teknologi

- **Python 3.x**
- **GeoPandas** — pengolahan data spasial
- **Folium** — peta interaktif (berbasis Leaflet.js)
- **Matplotlib** — visualisasi statis
- **Pandas** — manipulasi data
