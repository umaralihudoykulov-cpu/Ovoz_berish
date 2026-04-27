from django.conf import settings
from django.db import models
from django.utils.text import slugify


class Savol(models.Model):
    sarlavha = models.CharField(max_length=255, verbose_name="Savol sarlavhasi")
    tavsif = models.TextField(blank=True, null=True, verbose_name="Savol haqida qisqa izoh")
    slug = models.SlugField(unique=True, blank=True)
    faol = models.BooleanField(default=True, verbose_name="Faolmi")
    yaratilgan_sana = models.DateTimeField(auto_now_add=True)
    yangilangan_sana = models.DateTimeField(auto_now=True)
    yaratuvchi = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='yaratilgan_savollar'
    )

    class Meta:
        verbose_name = "Savol"
        verbose_name_plural = "Savollar"
        ordering = ['-yaratilgan_sana']

    def __str__(self):
        return self.sarlavha

    def save(self, *args, **kwargs):
        if not self.slug:
            asosiy_slug = slugify(self.sarlavha)
            slug = asosiy_slug
            raqam = 1
            while Savol.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{asosiy_slug}-{raqam}"
                raqam += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def jami_ovozlar_soni(self):
        return Ovoz.objects.filter(variant__savol=self).count()


class Variant(models.Model):
    savol = models.ForeignKey(
        Savol,
        on_delete=models.CASCADE,
        related_name='variantlar'
    )
    matn = models.CharField(max_length=255, verbose_name="Variant matni")
    tartib = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = "Variant"
        verbose_name_plural = "Variantlar"
        ordering = ['tartib', 'id']

    def __str__(self):
        return f"{self.savol.sarlavha} -> {self.matn}"

    def ovozlar_soni(self):
        return self.ovozlar.count()

    def foiz(self):
        jami = self.savol.jami_ovozlar_soni()
        if jami == 0:
            return 0
        return round((self.ovozlar_soni() / jami) * 100, 2)


class Ovoz(models.Model):
    variant = models.ForeignKey(
        Variant,
        on_delete=models.CASCADE,
        related_name='ovozlar'
    )
    foydalanuvchi = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='berilgan_ovozlar'
    )
    sessiya_kodi = models.CharField(max_length=100, blank=True, null=True)
    yaratilgan_sana = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Ovoz"
        verbose_name_plural = "Ovozlar"

    def __str__(self):
        if self.foydalanuvchi:
            return f"{self.foydalanuvchi} -> {self.variant.matn}"
        return f"{self.sessiya_kodi} -> {self.variant.matn}"