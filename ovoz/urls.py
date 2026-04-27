from django.urls import path
from .views import (
    admin_panel,
    bosh_sahifa,
    chiqish_sahifasi,
    kirish_sahifasi,
    ovoz_berish,
    savol_detal,
    savol_ochirish,
    savol_tahrirlash,
    savol_yaratish,
)

urlpatterns = [
    path('', bosh_sahifa, name='bosh_sahifa'),
    path('kirish/', kirish_sahifasi, name='kirish'),
    path('chiqish/', chiqish_sahifasi, name='chiqish'),
    path('savol/<slug:slug>/', savol_detal, name='savol_detal'),
    path('savol/<slug:slug>/ovoz-berish/', ovoz_berish, name='ovoz_berish'),
    path('admin-panel/', admin_panel, name='admin_panel'),
    path('admin-panel/yangi-savol/', savol_yaratish, name='savol_yaratish'),
    path('admin-panel/tahrirlash/<int:savol_id>/', savol_tahrirlash, name='savol_tahrirlash'),
    path('admin-panel/ochirish/<int:savol_id>/', savol_ochirish, name='savol_ochirish'),
]