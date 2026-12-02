# SIM-Kopi Arabika Sumatera Utara

Dashboard statis untuk GitHub Pages dengan tema hijau hutan, krem, dan cokelat kopi. Menampilkan ringkasan lima kabupaten, grafik produksi, perbandingan luas tanaman, kontribusi produksi, serta tabel pencarian wilayah.

## Isi repository
- `index.html` — struktur halaman dashboard.
- `style.css` — tema, latar, layout responsif, dan warna.
- `app.js` — grafik Chart.js, pencarian, filter, dan pembacaan data.
- `data.json` — data yang dibaca oleh dashboard.

## Catatan koneksi database
GitHub Pages adalah hosting statis. Jangan pernah menaruh Neon connection string, username, password, atau kredensial database di `app.js`, `index.html`, maupun file publik. Browser pengunjung dapat membaca semua file di repository.

Alur yang aman untuk tugas ini:
1. Sinkronkan database Neon menggunakan Google Colab seperti sebelumnya.
2. Dari database pusat, ekspor data menjadi JSON.
3. Unduh file JSON dan ganti `data.json` pada repository ini.
4. Commit dan push perubahan. GitHub Pages akan menampilkan data terbaru setelah deployment.

Contoh ekspor JSON dari Google Colab (jalankan setelah koneksi `db_pusat` tersedia):

```python
import psycopg2, json
from google.colab import files

conn = psycopg2.connect(db_pusat)
try:
    cur = conn.cursor()
    cur.execute("""
        SELECT kabupaten, kecamatan, level_data, tahun,
               luas_total_ha, luas_tm_ha, produksi_ton, sumber_data
        FROM kopi_arabika_pusat_kecamatan
        ORDER BY kabupaten, level_data, kecamatan
    """)
    columns = [d[0] for d in cur.description]
    data = [dict(zip(columns, row)) for row in cur.fetchall()]
    payload = {
        "metadata": {
            "judul": "SIM-Kopi Arabika Sumatera Utara",
            "catatan": "Periksa tahun dan sumber masing-masing baris sebelum membandingkan data."
        },
        "data": data
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2, default=str)
    files.download("data.json")
finally:
    cur.close()
    conn.close()
```

## Deploy ke GitHub Pages
1. Login ke https://github.com/ lalu buat repository baru, misalnya `sim-kopi-arabika-sumut`.
2. Upload `index.html`, `style.css`, `app.js`, `data.json`, dan `README.md` ke root repository.
3. Buka **Settings → Pages**.
4. Pada **Build and deployment**, pilih **Deploy from a branch**.
5. Pilih branch `main` dan folder `/ (root)`, lalu klik **Save**.
6. Tunggu proses deployment. Alamat website akan muncul di halaman Pages, biasanya `https://USERNAME.github.io/sim-kopi-arabika-sumut/`.

## Tentang angka awal
`data.json` bawaan berisi lima baris ringkasan kabupaten yang disiapkan untuk preview. Rincian kecamatan akan muncul setelah file ini diganti dengan hasil ekspor dari database pusat. Pastikan tahun, sumber, dan nilai NULL tetap dipertahankan.
