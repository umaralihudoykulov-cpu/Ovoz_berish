from django.contrib import admin
from .models import Savol, Variant, Ovoz


class VariantInline(admin.TabularInline):
    model = Variant
    extra = 2


@admin.register(Savol)
class SavolAdmin(admin.ModelAdmin):
    list_display = ('sarlavha', 'faol', 'yaratuvchi', 'yaratilgan_sana')
    list_filter = ('faol', 'yaratilgan_sana')
    search_fields = ('sarlavha', 'tavsif')
    prepopulated_fields = {'slug': ('sarlavha',)}
    inlines = [VariantInline]


@admin.register(Variant)
class VariantAdmin(admin.ModelAdmin):
    list_display = ('matn', 'savol', 'tartib')
    list_filter = ('savol',)
    search_fields = ('matn',)


@admin.register(Ovoz)
class OvozAdmin(admin.ModelAdmin):
    list_display = ('variant', 'foydalanuvchi', 'sessiya_kodi', 'yaratilgan_sana')
    list_filter = ('yaratilgan_sana',)
    search_fields = ('variant__matn', 'foydalanuvchi__username', 'sessiya_kodi')