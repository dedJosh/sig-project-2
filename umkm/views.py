from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Sum
from django.shortcuts import get_object_or_404, redirect, render

from .cleaning import hitung_klaster
from .forms import UmkmForm
from .models import KategoriUmkm, Kecamatan, Umkm


def filter_data(request):
    data = Umkm.objects.select_related('kecamatan', 'kategori_umkm')
    if request.GET.get('kecamatan'):
        data = data.filter(kecamatan_id=request.GET['kecamatan'])
    if request.GET.get('kategori'):
        data = data.filter(kategori_umkm_id=request.GET['kategori'])
    if request.GET.get('harga'):
        data = data.filter(kategori_harga=request.GET['harga'])
    if request.GET.get('klaster'):
        data = data.filter(klaster=request.GET['klaster'])
    if request.GET.get('online'):
        data = data.filter(order_online=request.GET['online'] == '1')
    if request.GET.get('q'):
        data = data.filter(nama__icontains=request.GET['q'])
    return data


def dashboard(request):
    data = filter_data(request)
    jumlah = data.count()
    online = data.filter(order_online=True).count()

    per_kecamatan = list(
        data.values('kecamatan__name', 'kecamatan__latitude', 'kecamatan__longitude')
        .annotate(jumlah=Count('id'), rating=Avg('rating'))
        .order_by('-jumlah')
    )
    per_harga = list(data.values('kategori_harga').annotate(jumlah=Count('id')).order_by('kategori_harga'))
    per_jalan = list(data.values('lokasi_jalan').annotate(jumlah=Count('id')).order_by('-jumlah'))
    per_kategori = list(data.values('kategori_umkm__nama').annotate(jumlah=Count('id')).order_by('-jumlah')[:8])
    per_klaster = list(
        data.values('klaster', 'label_klaster')
        .annotate(jumlah=Count('id'), rating=Avg('rating'), review=Avg('jml_review'))
        .order_by('-klaster')
    )

    titik = []
    for u in data:
        titik.append({
            'id': u.id,
            'nama': u.nama,
            'lat': u.latitude,
            'lon': u.longitude,
            'rating': u.rating,
            'review': u.jml_review,
            'kecamatan': u.kecamatan.name,
            'kategori': u.kategori_umkm.nama,
            'harga': u.kategori_harga,
            'harga_label': u.get_kategori_harga_display(),
            'jalan': u.get_lokasi_jalan_display(),
            'online': u.order_online,
            'klaster': u.klaster,
            'label_klaster': u.label_klaster,
        })

    context = {
        'jumlah': jumlah,
        'rata_rating': data.aggregate(r=Avg('rating'))['r'] or 0,
        'total_review': data.aggregate(r=Sum('jml_review'))['r'] or 0,
        'persen_online': online / jumlah * 100 if jumlah else 0,
        'jumlah_kecamatan': len(per_kecamatan),
        'kecamatan_terbanyak': per_kecamatan[0]['kecamatan__name'] if per_kecamatan else '-',
        'per_klaster': per_klaster,
        'teratas': data.order_by('-jml_review')[:10],
        'data_peta': {
            'titik': titik,
            'per_kecamatan': per_kecamatan,
            'per_harga': per_harga,
            'per_jalan': per_jalan,
            'per_kategori': per_kategori,
        },
        'list_kecamatan': Kecamatan.objects.all(),
        'list_kategori': KategoriUmkm.objects.all(),
        'list_harga': Umkm.Harga.choices,
    }
    return render(request, 'umkm/dashboard.html', context)


def umkm_list(request):
    data = filter_data(request)
    halaman = Paginator(data, 20).get_page(request.GET.get('page'))
    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'umkm/umkm_list.html', {
        'halaman': halaman,
        'list_kecamatan': Kecamatan.objects.all(),
        'params': params.urlencode(),
    })


def umkm_tambah(request):
    form = UmkmForm(request.POST or None)
    if form.is_valid():
        umkm = form.save()
        hitung_klaster(Umkm.objects.all())
        messages.success(request, f'UMKM "{umkm.nama}" berhasil ditambahkan.')
        return redirect('umkm_list')
    return render(request, 'umkm/umkm_form.html', {'form': form})


def umkm_ubah(request, pk):
    umkm = get_object_or_404(Umkm, pk=pk)
    form = UmkmForm(request.POST or None, instance=umkm)
    if form.is_valid():
        form.save()
        hitung_klaster(Umkm.objects.all())
        messages.success(request, f'UMKM "{umkm.nama}" berhasil diubah.')
        return redirect('umkm_list')
    return render(request, 'umkm/umkm_form.html', {'form': form, 'umkm': umkm})


def umkm_hapus(request, pk):
    umkm = get_object_or_404(Umkm, pk=pk)
    if request.method == 'POST':
        umkm.delete()
        hitung_klaster(Umkm.objects.all())
        messages.success(request, f'UMKM "{umkm.nama}" berhasil dihapus.')
        return redirect('umkm_list')
    return render(request, 'umkm/umkm_hapus.html', {'umkm': umkm})
