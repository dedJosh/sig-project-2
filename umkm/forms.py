from django import forms

from .models import Umkm


class UmkmForm(forms.ModelForm):
    class Meta:
        model = Umkm
        fields = ['nama', 'kecamatan', 'kategori_umkm', 'latitude', 'longitude', 'rating', 'jml_review',
                  'kategori_harga', 'lokasi_jalan', 'order_online']
        widgets = {
            'nama': forms.TextInput(attrs={'class': 'form-control'}),
            'kecamatan': forms.Select(attrs={'class': 'form-select'}),
            'kategori_umkm': forms.Select(attrs={'class': 'form-select'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'rating': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'jml_review': forms.NumberInput(attrs={'class': 'form-control'}),
            'kategori_harga': forms.Select(attrs={'class': 'form-select'}),
            'lokasi_jalan': forms.Select(attrs={'class': 'form-select'}),
            'order_online': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
