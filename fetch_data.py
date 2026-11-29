import pandas as pd
import requests

# 1. Daftar 8 titik koordinat riil di Kabupaten Banyumas
# Mencakup 4 Kecamatan di Kota Purwokerto (Kawasan Unsoed) + 4 Kecamatan Penyangga
lokasi_banyumas = [
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kawasan Purwokerto (Unsoed)",
        "kecamatan": "Purwokerto Utara",
        "kelurahan_utama": "Grendeng & Karangwangkal (Kampus Unsoed)",
        "lat": -7.4045,
        "lon": 109.2470,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kawasan Purwokerto (Unsoed)",
        "kecamatan": "Purwokerto Timur",
        "kelurahan_utama": "Kranji & Sokanegara (Pusat Kota)",
        "lat": -7.4243,
        "lon": 109.2478,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kawasan Purwokerto (Unsoed)",
        "kecamatan": "Purwokerto Selatan",
        "kelurahan_utama": "Berkoh & Teluk",
        "lat": -7.4422,
        "lon": 109.2345,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Kawasan Purwokerto (Unsoed)",
        "kecamatan": "Purwokerto Barat",
        "kelurahan_utama": "Kober & Kedungwuluh (Stasiun PWT)",
        "lat": -7.4231,
        "lon": 109.2165,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Banyumas Penyangga",
        "kecamatan": "Baturraden",
        "kelurahan_utama": "Ketenger & Kemutug (Lereng Slamet)",
        "lat": -7.3142,
        "lon": 109.2289,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Banyumas Penyangga",
        "kecamatan": "Sokaraja",
        "kelurahan_utama": "Sokaraja Tengah & Kulon (Timur PWT)",
        "lat": -7.4569,
        "lon": 109.2931,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Banyumas Penyangga",
        "kecamatan": "Ajibarang",
        "kelurahan_utama": "Ajibarang Wetan & Kulon (Barat PWT)",
        "lat": -7.4125,
        "lon": 109.0764,
    },
    {
        "kabupaten": "Kabupaten Banyumas",
        "wilayah": "Banyumas Penyangga",
        "kecamatan": "Banyumas",
        "kelurahan_utama": "Sudagaran & Kejawar (Selatan / Kota Lama)",
        "lat": -7.5150,
        "lon": 109.2942,
    },
]

semua_data = []
url = "https://api.open-meteo.com/v1/forecast"

# 2. Tarik data riil dari Open-Meteo API (7 hari historis + 7 hari prediksi)
for lokasi in lokasi_banyumas:
    params = {
        "latitude": lokasi["lat"],
        "longitude": lokasi["lon"],
        "hourly": [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "wind_speed_10m",
        ],
        "timezone": "Asia/Jakarta",
        "past_days": 7,
        "forecast_days": 7,
    }

    response = requests.get(url, params=params, timeout=30)
    if response.status_code == 200:
        hourly = response.json()["hourly"]
        df_temp = pd.DataFrame({
            "waktu": hourly["time"],
            "kabupaten": lokasi["kabupaten"],
            "wilayah": lokasi["wilayah"],
            "kecamatan": lokasi["kecamatan"],
            "kelurahan_utama": lokasi["kelurahan_utama"],
            "latitude": lokasi["lat"],
            "longitude": lokasi["lon"],
            "suhu_c": hourly["temperature_2m"],
            "kelembapan_persen": hourly["relative_humidity_2m"],
            "curah_hujan_mm": hourly["precipitation"],
            "kecepatan_angin_kmh": hourly["wind_speed_10m"],
        })
        semua_data.append(df_temp)
    else:
        print(
            f"Gagal menarik data untuk {lokasi['kecamatan']}: HTTP"
            f" {response.status_code}"
        )

# 3. Gabungkan dan bersihkan dataset menggunakan Pandas
df_banyumas = pd.concat(semua_data, ignore_index=True)
df_banyumas["waktu"] = pd.to_datetime(df_banyumas["waktu"])

waktu_sekarang = pd.Timestamp.now().floor("h")
df_banyumas["jenis_data"] = df_banyumas["waktu"].apply(
    lambda x: "Historis" if x <= waktu_sekarang else "Prediksi"
)

# Hapus baris kosong jika ada
df_banyumas.dropna(inplace=True)

# 4. Simpan menjadi file CSV siap pakai
output_file = "dataset_cuaca_banyumas.csv"
df_banyumas.to_csv(output_file, index=False)

print(f"Berhasil! File '{output_file}' siap digunakan.")
print(f"Total baris data bersih: {len(df_banyumas)}")
print(df_banyumas.head())