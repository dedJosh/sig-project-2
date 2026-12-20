from django.contrib import admin

from .models import KategoriUmkm, Kecamatan, Umkm


@admin.register(Umkm)
class UmkmAdmin(admin.ModelAdmin):
    list_display = ['nama', 'kecamatan', 'kategori_umkm', 'rating', 'jml_review', 'kategori_harga', 'label_klaster']
    list_filter = ['kecamatan', 'kategori_harga', 'lokasi_jalan', 'order_online', 'label_klaster']
    search_fields = ['nama']


admin.site.register(Kecamatan)
admin.site.register(KategoriUmkm)
