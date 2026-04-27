from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth import logout
from .forms import KirishFormasi, SavolFormasi, VariantlarFormasi
from .models import Ovoz, Savol, Variant


def adminmi(foydalanuvchi):
    return foydalanuvchi.is_authenticated and foydalanuvchi.is_staff


def sessiya_kodini_olish(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def foydalanuvchi_ovoz_berganmi(request, savol):
    if request.user.is_authenticated:
        return Ovoz.objects.filter(
            foydalanuvchi=request.user,
            variant__savol=savol
        ).exists()

    sessiya_kodi = sessiya_kodini_olish(request)
    return Ovoz.objects.filter(
        sessiya_kodi=sessiya_kodi,
        variant__savol=savol
    ).exists()


def natijalarni_tayyorlash(savol):
    natijalar = []
    jami = savol.jami_ovozlar_soni()

    for variant in savol.variantlar.all():
        variant_ovozlari = variant.ovozlar_soni()
        foiz = 0
        if jami > 0:
            foiz = round((variant_ovozlari / jami) * 100, 2)

        natijalar.append({
            'id': variant.id,
            'matn': variant.matn,
            'ovozlar_soni': variant_ovozlari,
            'foiz': foiz,
        })

    return natijalar


def bosh_sahifa(request):
    savollar = Savol.objects.filter(faol=True).prefetch_related('variantlar')
    savollar_malumoti = []

    for savol in savollar:
        savollar_malumoti.append({
            'savol': savol,
            'ovoz_bergan': foydalanuvchi_ovoz_berganmi(request, savol),
            'natijalar': natijalarni_tayyorlash(savol),
        })

    return render(request, 'ovoz/bosh_sahifa.html', {
        'savollar_malumoti': savollar_malumoti
    })


def kirish_sahifasi(request):
    if request.user.is_authenticated:
        return redirect('bosh_sahifa')

    if request.method == 'POST':
        form = KirishFormasi(request, data=request.POST)
        if form.is_valid():
            foydalanuvchi = form.get_user()
            login(request, foydalanuvchi)
            messages.success(request, "Tizimga muvaffaqiyatli kirdingiz.")
            return redirect('bosh_sahifa')
        messages.error(request, "Login yoki parol noto‘g‘ri.")
    else:
        form = KirishFormasi()

    return render(request, 'ovoz/kirish.html', {'form': form})


def savol_detal(request, slug):
    savol = get_object_or_404(Savol.objects.prefetch_related('variantlar'), slug=slug, faol=True)
    ovoz_bergan = foydalanuvchi_ovoz_berganmi(request, savol)
    natijalar = natijalarni_tayyorlash(savol)

    return render(request, 'ovoz/savol_detal.html', {
        'savol': savol,
        'ovoz_bergan': ovoz_bergan,
        'natijalar': natijalar,
    })


def ovoz_berish(request, slug):
    if request.method != 'POST':
        return redirect('bosh_sahifa')

    savol = get_object_or_404(Savol, slug=slug, faol=True)

    if foydalanuvchi_ovoz_berganmi(request, savol):
        messages.warning(request, "Siz bu savolga avval ovoz bergansiz.")
        return redirect('savol_detal', slug=savol.slug)

    variant_id = request.POST.get('variant')

    if not variant_id:
        messages.error(request, "Iltimos, variant tanlang.")
        return redirect('savol_detal', slug=savol.slug)

    variant = get_object_or_404(Variant, id=variant_id, savol=savol)

    try:
        with transaction.atomic():
            if request.user.is_authenticated:
                Ovoz.objects.create(
                    variant=variant,
                    foydalanuvchi=request.user
                )
            else:
                Ovoz.objects.create(
                    variant=variant,
                    sessiya_kodi=sessiya_kodini_olish(request)
                )

        messages.success(request, "Ovozingiz muvaffaqiyatli qabul qilindi.")
    except IntegrityError:
        messages.error(request, "Ovoz berishda xatolik yuz berdi.")

    return redirect('savol_detal', slug=savol.slug)


@login_required
@user_passes_test(adminmi)
def admin_panel(request):
    savollar = Savol.objects.prefetch_related('variantlar').all()
    return render(request, 'ovoz/admin_panel.html', {
        'savollar': savollar
    })


@login_required
@user_passes_test(adminmi)
def savol_yaratish(request):
    if request.method == 'POST':
        savol_forma = SavolFormasi(request.POST)
        variant_forma = VariantlarFormasi(request.POST)

        if savol_forma.is_valid() and variant_forma.is_valid():
            variantlar = variant_forma.tozalangan_variantlar()

            if len(variantlar) < 2:
                messages.error(request, "Kamida 2 ta variant kiritishingiz kerak.")
            else:
                savol = savol_forma.save(commit=False)
                savol.yaratuvchi = request.user
                savol.save()

                for index, variant_matni in enumerate(variantlar, start=1):
                    Variant.objects.create(
                        savol=savol,
                        matn=variant_matni,
                        tartib=index
                    )

                messages.success(request, "Yangi savol muvaffaqiyatli yaratildi.")
                return redirect('admin_panel')
    else:
        savol_forma = SavolFormasi()
        variant_forma = VariantlarFormasi()

    return render(request, 'ovoz/savol_forma.html', {
        'savol_forma': savol_forma,
        'variant_forma': variant_forma,
        'sahifa_sarlavhasi': 'Yangi savol qo‘shish',
        'tugma_matni': 'Saqlash',
        'tahrirlash_rejimi': False,
    })


@login_required
@user_passes_test(adminmi)
def savol_tahrirlash(request, savol_id):
    savol = get_object_or_404(Savol, id=savol_id)
    mavjud_variantlar = savol.variantlar.all().order_by('tartib', 'id')

    boshlangich_qiymatlar = {
        'variant_1': mavjud_variantlar[0].matn if len(mavjud_variantlar) > 0 else '',
        'variant_2': mavjud_variantlar[1].matn if len(mavjud_variantlar) > 1 else '',
        'variant_3': mavjud_variantlar[2].matn if len(mavjud_variantlar) > 2 else '',
        'variant_4': mavjud_variantlar[3].matn if len(mavjud_variantlar) > 3 else '',
        'variant_5': mavjud_variantlar[4].matn if len(mavjud_variantlar) > 4 else '',
    }

    if request.method == 'POST':
        savol_forma = SavolFormasi(request.POST, instance=savol)
        variant_forma = VariantlarFormasi(request.POST)

        if savol_forma.is_valid() and variant_forma.is_valid():
            yangi_variantlar = variant_forma.tozalangan_variantlar()

            if len(yangi_variantlar) < 2:
                messages.error(request, "Kamida 2 ta variant bo‘lishi kerak.")
            else:
                yangilangan_savol = savol_forma.save()
                yangilangan_savol.variantlar.all().delete()

                for index, variant_matni in enumerate(yangi_variantlar, start=1):
                    Variant.objects.create(
                        savol=yangilangan_savol,
                        matn=variant_matni,
                        tartib=index
                    )

                messages.success(request, "Savol muvaffaqiyatli yangilandi.")
                return redirect('admin_panel')
    else:
        savol_forma = SavolFormasi(instance=savol)
        variant_forma = VariantlarFormasi(initial=boshlangich_qiymatlar)

    return render(request, 'ovoz/savol_forma.html', {
        'savol_forma': savol_forma,
        'variant_forma': variant_forma,
        'sahifa_sarlavhasi': 'Savolni tahrirlash',
        'tugma_matni': 'Yangilash',
        'tahrirlash_rejimi': True,
    })


@login_required
@user_passes_test(adminmi)
def savol_ochirish(request, savol_id):
    savol = get_object_or_404(Savol, id=savol_id)

    if request.method == 'POST':
        savol.delete()
        messages.success(request, "Savol muvaffaqiyatli o‘chirildi.")
        return redirect('admin_panel')

    return render(request, 'ovoz/savol_ochirish.html', {
        'savol': savol
    })

def chiqish_sahifasi(request):
    if request.method == 'POST':
        if request.user.is_authenticated:
            logout(request)
        request.session.flush()
        messages.success(request, "Siz tizimdan chiqdingiz.")
    return redirect('bosh_sahifa')