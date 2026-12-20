from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('umkm/', views.umkm_list, name='umkm_list'),
    path('umkm/tambah/', views.umkm_tambah, name='umkm_tambah'),
    path('umkm/<int:pk>/ubah/', views.umkm_ubah, name='umkm_ubah'),
    path('umkm/<int:pk>/hapus/', views.umkm_hapus, name='umkm_hapus'),
]
