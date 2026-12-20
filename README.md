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

## Online gratis di PythonAnywhere

Versi online: https://joshua123.pythonanywhere.com

GitHub Pages hanya bisa menampilkan HTML statis, jadi tidak bisa menjalankan Django + database.
PythonAnywhere (akun gratis "Beginner") bisa menjalankan Django dengan SQLite, termasuk CRUD.
Ganti `USERNAME` dengan username PythonAnywhere kalian.

1. Daftar akun gratis di https://www.pythonanywhere.com
2. Buka **Consoles → Bash**, lalu jalankan:

   ```bash
   git clone https://github.com/dedJosh/sig-project-2.git
   cd sig-project-2
   mkvirtualenv --python=python3.13 sig
   pip install -r requirements.txt
   python manage.py collectstatic --noinput
   python manage.py createsuperuser
   python -c "import secrets; print(secrets.token_urlsafe(50))"   # salin hasilnya untuk SECRET_KEY
   ```

   Django 6.1 butuh Python 3.12 ke atas. Kalau 3.13 tidak ada, pakai versi terbaru yang tersedia.

3. Buka tab **Web → Add a new web app → Manual configuration**, pilih versi Python yang sama.
4. Di halaman Web app:
   - **Source code**: `/home/USERNAME/sig-project-2`
   - **Virtualenv**: `/home/USERNAME/.virtualenvs/sig`
   - **Static files**: URL `/static/` → Directory `/home/USERNAME/sig-project-2/staticfiles`
   - Klik file **WSGI configuration**, hapus semua isinya, ganti dengan:

     ```python
     import os
     import sys

     path = '/home/USERNAME/sig-project-2'
     if path not in sys.path:
         sys.path.insert(0, path)

     os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
     os.environ['DJANGO_DEBUG'] = '0'
     os.environ['DJANGO_SECRET_KEY'] = 'TEMPEL-HASIL-SECRETS-DI-SINI'

     from django.core.wsgi import get_wsgi_application
     application = get_wsgi_application()
     ```

5. Klik **Reload**, lalu buka `https://USERNAME.pythonanywhere.com`.

Kalau ada perubahan kode: di Bash PythonAnywhere jalankan `cd sig-project-2 && git pull`, lalu klik **Reload**.
Akun gratis harus login dan menekan tombol "Run until 1 month from today" di tab Web paling tidak sekali sebulan.
