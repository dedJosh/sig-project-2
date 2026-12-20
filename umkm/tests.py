from django.test import TestCase

from . import cleaning
from .models import KategoriUmkm, Kecamatan, Umkm


class CleaningTest(TestCase):
    def test_koordinat(self):
        self.assertEqual(cleaning.parse_koordinat(-6.3457, 106.7802), (-6.3457, 106.7802))
        self.assertEqual(cleaning.parse_koordinat('-6.3681, ', 106.83), (-6.3681, 106.83))
        self.assertEqual(cleaning.parse_koordinat('--6.4067', 106.8878), (-6.4067, 106.8878))
        self.assertEqual(cleaning.parse_koordinat('-6. 3813', 106.8048), (-6.3813, 106.8048))
        self.assertEqual(cleaning.parse_koordinat(106.8, -6.4), (-6.4, 106.8))
        self.assertIsNone(cleaning.parse_koordinat('Jl. Raya Bojongsari', 'Jl. Durian'))
        self.assertIsNone(cleaning.parse_koordinat(-6.24, 107.0))

    def test_kolom_lain(self):
        self.assertEqual(cleaning.parse_rating('4,5/5'), 4.5)
        self.assertEqual(cleaning.parse_review('3.555 Review'), 3555)
        self.assertEqual(cleaning.parse_review('(101 review)'), 101)
        self.assertEqual(cleaning.parse_harga('> Rp. 50.000 - Premium'), 4)
        self.assertEqual(cleaning.parse_jalan('Fakultas Ekonomi UI, Kukusan'), 6)
        self.assertEqual(cleaning.parse_kecamatan('327604 - Limo'), ('327604', 'Limo'))
        self.assertIsNone(cleaning.parse_kecamatan('327506 - Bekasi Barat'))


class WebTest(TestCase):
    def setUp(self):
        self.kec = Kecamatan.objects.create(kode='327606', name='Beji', latitude=-6.37, longitude=106.82)
        self.kat = KategoriUmkm.objects.create(nama='Independen / Lainnya')
        data = [(4.9, 900), (4.8, 15), (2.0, 20), (4.7, 10), (4.6, 800), (2.2, 30)]
        for i, (rating, review) in enumerate(data):
            Umkm.objects.create(nama=f'Kopi {i}', latitude=-6.37, longitude=106.82, rating=rating, jml_review=review,
                                kecamatan=self.kec, kategori_umkm=self.kat, kategori_harga=3, lokasi_jalan=1)
        cleaning.hitung_klaster(Umkm.objects.all())

    def form(self, **ubah):
        data = {'nama': 'Kopi Baru', 'kecamatan': self.kec.id, 'kategori_umkm': self.kat.id, 'latitude': -6.36,
                'longitude': 106.83, 'rating': 4.4, 'jml_review': 12, 'kategori_harga': 2, 'lokasi_jalan': 3}
        data.update(ubah)
        return data

    def test_klaster(self):
        self.assertEqual(Umkm.objects.get(nama='Kopi 0').label_klaster, 'Populer')
        self.assertEqual(Umkm.objects.get(nama='Kopi 1').label_klaster, 'Berkembang')
        self.assertEqual(Umkm.objects.get(nama='Kopi 2').label_klaster, 'Rating Rendah')

    def test_dashboard_filter(self):
        self.assertEqual(self.client.get('/', {'kecamatan': self.kec.id}).context['jumlah'], 6)
        self.assertEqual(self.client.get('/', {'harga': 1}).context['jumlah'], 0)

    def test_crud(self):
        self.client.post('/umkm/tambah/', self.form())
        umkm = Umkm.objects.get(nama='Kopi Baru')
        self.client.post(f'/umkm/{umkm.pk}/ubah/', self.form(nama='Kopi Ubah'))
        self.assertTrue(Umkm.objects.filter(nama='Kopi Ubah').exists())
        self.client.post(f'/umkm/{umkm.pk}/hapus/')
        self.assertFalse(Umkm.objects.filter(pk=umkm.pk).exists())

    def test_koordinat_luar_depok_ditolak(self):
        self.client.post('/umkm/tambah/', self.form(latitude=-6.2, longitude=107.0))
        self.assertFalse(Umkm.objects.filter(nama='Kopi Baru').exists())
