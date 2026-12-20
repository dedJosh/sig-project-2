# Project 2 SIG — WebGIS UMKM Coffee Shop Kota Depok

Kelas Rabu Pagi · Sistem Informasi Geografis 2026-1 · STT Terpadu Nurul Fikri

Website Django untuk dashboard analisis coffee shop (UMKM) di Kota Depok: database SQLite, CRUD data,
kartu ringkasan, filter wilayah (kecamatan) dan atribut, peta Leaflet (titik per harga, titik per klaster,
lingkaran jumlah per kecamatan, basemap jalan/citra), grafik Chart.js, dan klaster K-Means popularitas.

## Menjalankan

```
pip install -r requirements.txt
python manage.py migrate
python manage.py import_umkm          # impor data/umkm_depok.xlsx (hasil survei kelas)
python manage.py runserver
```

Buka http://127.0.0.1:8000/ (dashboard) dan http://127.0.0.1:8000/umkm/ (kelola data / CRUD).
Untuk halaman /admin/, buat akun dulu: `python manage.py createsuperuser`.

Tes: `python manage.py test umkm`

## Struktur (sesuai ERD dosen)

- `kecamatan` (id, kode, name, latitude, longitude) — titik pusat = rata-rata koordinat UMKM di kecamatan itu
- `kategori_umkm` (id, nama) — afiliasi franchise ("Independen / Lainnya" untuk non-franchise)
- `umkm` (id, nama, latitude, longitude, rating, jml_review, kecamatan_id, kategori_umkm_id,
  kategori_harga, lokasi_jalan, order_online, klaster, label_klaster)

## Pembersihan data (`umkm/cleaning.py`)

Dari 239 baris jawaban form: 38 duplikat, 2 tanpa nama, dan 9 dengan koordinat tidak valid atau di luar Depok
dibuang, sehingga tersisa 190 UMKM. Data dianggap duplikat kalau namanya sama dan jaraknya kurang dari 250 m,
atau namanya sama dan jumlah review-nya sama persis. Dari data yang dobel, yang dipakai adalah yang review-nya
paling banyak. Koordinat yang salah format (koma ganda, spasi, tanda minus ganda,
lat/lon tertukar) diperbaiki, rating "4,5/5" menjadi 4.5, review "3.555 Review" menjadi 3555, dan jawaban
jalan isian bebas dipetakan ke 6 kategori. 2 UMKM tanpa kecamatan diisi dengan pusat kecamatan terdekat.
