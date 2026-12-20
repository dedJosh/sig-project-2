import math
import re

from .models import DEPOK_LAT, DEPOK_LON, Umkm


def ambil_angka(nilai):
    if isinstance(nilai, (int, float)):
        return float(nilai)
    teks = str(nilai or '').replace(' ', '').replace('--', '-')
    hasil = re.search(r'-?\d+\.\d+', teks)
    if hasil:
        return float(hasil.group())
    return None


def parse_koordinat(lat, lon):
    lat = ambil_angka(lat)
    lon = ambil_angka(lon)
    if lat is None or lon is None:
        return None
    if abs(lat) > 90:
        lat, lon = lon, lat
    # Depok ada di lintang selatan & bujur timur
    lat = -abs(lat)
    lon = abs(lon)
    if DEPOK_LAT[0] <= lat <= DEPOK_LAT[1] and DEPOK_LON[0] <= lon <= DEPOK_LON[1]:
        return lat, lon
    return None


def parse_rating(nilai):
    hasil = re.search(r'\d+([.,]\d+)?', str(nilai or ''))
    if not hasil:
        return None
    rating = float(hasil.group().replace(',', '.'))
    if 0 <= rating <= 5:
        return rating
    return None


def parse_review(nilai):
    if isinstance(nilai, (int, float)):
        return int(nilai)
    hasil = re.search(r'\d[\d.,]*', str(nilai or ''))
    if not hasil:
        return 0
    # "3.555 Review" -> 3555
    return int(re.sub(r'\D', '', hasil.group()))


def parse_harga(nilai):
    teks = str(nilai or '')
    if teks.startswith('<'):
        return 1
    if '15.000 s.d' in teks:
        return 2
    if '25.000 s.d' in teks:
        return 3
    if teks.startswith('>'):
        return 4
    return None


def parse_jalan(nilai):
    teks = str(nilai or '').lower()
    if any(k in teks for k in ['gedung', 'mall', 'kampus', 'fakultas', 'kawasan komersial', 'ruko']):
        return 6
    if 'gang' in teks:
        return 5
    if 'penghubung' in teks:
        return 2
    if any(k in teks for k in ['raya', 'margonda', 'arteri']):
        return 1
    if any(k in teks for k in ['lingkungan', 'perumahan', 'residence']):
        return 4
    return 3


def parse_kecamatan(nilai):
    # contoh: "327604 - Limo", kode Depok selalu 3276xx
    hasil = re.match(r'\s*(3276\d\d)\s*-\s*(.+)', str(nilai or ''))
    if hasil:
        return hasil.group(1), hasil.group(2).strip()
    return None


def parse_kategori(nilai):
    teks = str(nilai or '').strip()
    if teks == '' or teks.lower().startswith('frenchise'):
        return 'Independen / Lainnya'
    return teks


def jarak(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def kmeans(data, k=3, iterasi=50):
    data_urut = sorted(data, key=sum)
    pusat = [data_urut[i * (len(data) - 1) // (k - 1)] for i in range(k)]
    for _ in range(iterasi):
        kelompok = [[] for _ in range(k)]
        for titik in data:
            terdekat = min(range(k), key=lambda c: jarak(titik, pusat[c]))
            kelompok[terdekat].append(titik)
        pusat_baru = []
        for c in range(k):
            if kelompok[c]:
                pusat_baru.append([sum(v) / len(kelompok[c]) for v in zip(*kelompok[c])])
            else:
                pusat_baru.append(pusat[c])
        if pusat_baru == pusat:
            break
        pusat = pusat_baru
    return pusat


LABEL_KLASTER = ['Rating Rendah', 'Berkembang', 'Populer']


def hitung_klaster(queryset):
    umkm = list(queryset)
    if len(umkm) < 3:
        return

    fitur = [[u.rating or 0, math.log1p(u.jml_review)] for u in umkm]
    rata = [sum(kolom) / len(kolom) for kolom in zip(*fitur)]
    sd = [math.sqrt(sum((x - m) ** 2 for x in kolom) / len(kolom)) or 1 for kolom, m in zip(zip(*fitur), rata)]
    data = [[(x - m) / s for x, m, s in zip(baris, rata, sd)] for baris in fitur]

    pusat = kmeans(data)
    # klaster dengan review terbanyak = Populer, sisanya dibedakan dari rating
    populer = max(range(3), key=lambda c: pusat[c][1])
    sisa = sorted([c for c in range(3) if c != populer], key=lambda c: pusat[c][0])
    nomor = {sisa[0]: 0, sisa[1]: 1, populer: 2}

    for u, baris in zip(umkm, data):
        c = min(range(3), key=lambda c: jarak(baris, pusat[c]))
        u.klaster = nomor[c]
        u.label_klaster = LABEL_KLASTER[u.klaster]
    Umkm.objects.bulk_update(umkm, ['klaster', 'label_klaster'])
