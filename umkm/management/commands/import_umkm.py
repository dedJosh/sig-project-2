import re

import openpyxl
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from umkm import cleaning
from umkm.models import KategoriUmkm, Kecamatan, Umkm


def cari_duplikat(baru, data):
    nama = re.sub(r'[^a-z0-9]', '', baru['nama'].lower())
    for lama in data:
        nama_sama = re.sub(r'[^a-z0-9]', '', lama['nama'].lower()) == nama
        if nama_sama and lama['review'] > 0 and lama['review'] == baru['review']:
            return lama
        dekat = abs(lama['lat'] - baru['lat']) < 0.0025 and abs(lama['lon'] - baru['lon']) < 0.0025  # +-250 m
        if not dekat:
            continue
        if nama_sama:
            return lama
        # nama beda ejaan tapi rating & jumlah review sama persis
        if lama['review'] > 0 and lama['review'] == baru['review'] and lama['rating'] == baru['rating']:
            return lama
    return None


class Command(BaseCommand):
    help = 'Import data UMKM coffee shop Depok dari file xlsx Google Form'

    def add_arguments(self, parser):
        parser.add_argument('--file', default=settings.BASE_DIR / 'data' / 'umkm_depok.xlsx')

    @transaction.atomic
    def handle(self, *args, **options):
        sheet = openpyxl.load_workbook(options['file'], read_only=True).worksheets[0]
        rows = [r for r in sheet.iter_rows(min_row=2, values_only=True) if any(r)]
        rows.sort(key=lambda r: str(r[0]))  # urut timestamp, data pertama yang dipakai

        data = []
        dibuang = {'nama kosong': 0, 'koordinat tidak valid': 0, 'harga kosong': 0, 'duplikat': 0}
        for r in rows:
            nama = str(r[2] or '').strip()
            koordinat = cleaning.parse_koordinat(r[5], r[6])
            harga = cleaning.parse_harga(r[9])
            if len(nama) < 2:
                dibuang['nama kosong'] += 1
                continue
            if koordinat is None:
                dibuang['koordinat tidak valid'] += 1
                continue
            if harga is None:
                dibuang['harga kosong'] += 1
                continue

            baru = {
                'nama': nama[:100],
                'lat': koordinat[0],
                'lon': koordinat[1],
                'kecamatan': cleaning.parse_kecamatan(r[4]),
                'rating': cleaning.parse_rating(r[7]),
                'review': cleaning.parse_review(r[8]),
                'harga': harga,
                'jalan': cleaning.parse_jalan(r[10]),
                'online': str(r[11]).strip().lower() == 'ya',
                'kategori': cleaning.parse_kategori(r[3]),
            }
            lama = cari_duplikat(baru, data)
            if lama:
                # pakai data yang jumlah reviewnya paling banyak (paling update)
                if baru['review'] > lama['review']:
                    lama.update(baru)
                dibuang['duplikat'] += 1
                continue
            data.append(baru)

        Umkm.objects.all().delete()
        Kecamatan.objects.all().delete()
        KategoriUmkm.objects.all().delete()

        # koordinat kecamatan = rata-rata koordinat UMKM di kecamatan tsb
        titik_kecamatan = {}
        for d in data:
            if d['kecamatan']:
                titik_kecamatan.setdefault(d['kecamatan'], []).append((d['lat'], d['lon']))
        kecamatan = {}
        for (kode, nama), titik in titik_kecamatan.items():
            kecamatan[kode] = Kecamatan.objects.create(
                kode=kode,
                name=nama,
                latitude=sum(t[0] for t in titik) / len(titik),
                longitude=sum(t[1] for t in titik) / len(titik),
            )

        kategori = {}
        for d in data:
            if d['kategori'] not in kategori:
                kategori[d['kategori']] = KategoriUmkm.objects.create(nama=d['kategori'])

        tanpa_kecamatan = 0
        for d in data:
            if d['kecamatan']:
                kec = kecamatan[d['kecamatan'][0]]
            else:
                # kecamatan tidak diisi, pakai kecamatan terdekat
                kec = min(kecamatan.values(), key=lambda k: (k.latitude - d['lat']) ** 2 + (k.longitude - d['lon']) ** 2)
                tanpa_kecamatan += 1
            Umkm.objects.create(
                nama=d['nama'],
                latitude=d['lat'],
                longitude=d['lon'],
                rating=d['rating'],
                jml_review=d['review'],
                kecamatan=kec,
                kategori_umkm=kategori[d['kategori']],
                kategori_harga=d['harga'],
                lokasi_jalan=d['jalan'],
                order_online=d['online'],
            )

        cleaning.hitung_klaster(Umkm.objects.all())

        print('Jumlah baris di file :', len(rows))
        for alasan, jumlah in dibuang.items():
            print(f'Dibuang ({alasan}) :', jumlah)
        print('Kecamatan diisi otomatis :', tanpa_kecamatan)
        print(f'Tersimpan {Umkm.objects.count()} UMKM, {Kecamatan.objects.count()} kecamatan, '
              f'{KategoriUmkm.objects.count()} kategori')
