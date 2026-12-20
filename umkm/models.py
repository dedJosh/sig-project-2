from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

# Batas kotak Kota Depok, dipakai untuk validasi koordinat
DEPOK_LAT = (-6.49, -6.30)
DEPOK_LON = (106.70, 106.93)


class Kecamatan(models.Model):
    kode = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()

    class Meta:
        db_table = 'kecamatan'
        ordering = ['name']
        verbose_name_plural = 'kecamatan'

    def __str__(self):
        return self.name


class KategoriUmkm(models.Model):
    nama = models.CharField(max_length=45, unique=True)

    class Meta:
        db_table = 'kategori_umkm'
        ordering = ['nama']
        verbose_name = 'kategori UMKM'
        verbose_name_plural = 'kategori UMKM'

    def __str__(self):
        return self.nama


class Umkm(models.Model):
    class Harga(models.IntegerChoices):
        EKONOMIS = 1, '< Rp15.000 (Ekonomis)'
        TERJANGKAU = 2, 'Rp15.000–25.000 (Terjangkau)'
        MENENGAH_ATAS = 3, 'Rp25.000–50.000 (Menengah Atas)'
        PREMIUM = 4, '> Rp50.000 (Premium)'

    class Jalan(models.IntegerChoices):
        RAYA_UTAMA = 1, 'Jalan Raya Utama'
        PENGHUBUNG = 2, 'Jalan Penghubung Antar Kawasan'
        LOKAL = 3, 'Jalan Lokal / Kelurahan'
        LINGKUNGAN = 4, 'Jalan Lingkungan / Perumahan'
        GANG = 5, 'Gang'
        GEDUNG = 6, 'Di Dalam Gedung / Kawasan'

    nama = models.CharField(max_length=100)
    latitude = models.FloatField(validators=[MinValueValidator(DEPOK_LAT[0]), MaxValueValidator(DEPOK_LAT[1])])
    longitude = models.FloatField(validators=[MinValueValidator(DEPOK_LON[0]), MaxValueValidator(DEPOK_LON[1])])
    rating = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(5)])
    jml_review = models.PositiveIntegerField('jumlah review', default=0)
    kecamatan = models.ForeignKey(Kecamatan, on_delete=models.PROTECT, related_name='umkm')
    kategori_umkm = models.ForeignKey(KategoriUmkm, on_delete=models.PROTECT, related_name='umkm',
                                      verbose_name='kategori / afiliasi')
    kategori_harga = models.IntegerField(choices=Harga.choices)
    lokasi_jalan = models.IntegerField(choices=Jalan.choices)
    order_online = models.BooleanField('bisa order online', default=False)
    klaster = models.IntegerField(null=True, blank=True, editable=False)
    label_klaster = models.CharField(max_length=100, blank=True, editable=False)

    class Meta:
        db_table = 'umkm'
        ordering = ['nama']
        verbose_name = 'UMKM'
        verbose_name_plural = 'UMKM'

    def __str__(self):
        return self.nama
