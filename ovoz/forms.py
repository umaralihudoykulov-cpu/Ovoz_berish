from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Savol


class KirishFormasi(AuthenticationForm):
    username = forms.CharField(
        label="Foydalanuvchi nomi",
        widget=forms.TextInput(attrs={
            'class': 'forma-kiritish',
            'placeholder': 'Login kiriting'
        })
    )
    password = forms.CharField(
        label="Parol",
        widget=forms.PasswordInput(attrs={
            'class': 'forma-kiritish',
            'placeholder': 'Parol kiriting'
        })
    )


class SavolFormasi(forms.ModelForm):
    class Meta:
        model = Savol
        fields = ['sarlavha', 'tavsif', 'faol']
        widgets = {
            'sarlavha': forms.TextInput(attrs={
                'class': 'forma-kiritish',
                'placeholder': 'Masalan: Sizga qaysi dasturlash tili yoqadi?'
            }),
            'tavsif': forms.Textarea(attrs={
                'class': 'forma-kiritish',
                'rows': 4,
                'placeholder': 'Savol uchun qisqa tavsif yozing'
            }),
            'faol': forms.CheckboxInput(attrs={
                'class': 'forma-belgi'
            }),
        }


class VariantlarFormasi(forms.Form):
    variant_1 = forms.CharField(
        label="1-variant",
        widget=forms.TextInput(attrs={'class': 'forma-kiritish', 'placeholder': 'Masalan: Python'})
    )
    variant_2 = forms.CharField(
        label="2-variant",
        widget=forms.TextInput(attrs={'class': 'forma-kiritish', 'placeholder': 'Masalan: CSS'})
    )
    variant_3 = forms.CharField(
        required=False,
        label="3-variant",
        widget=forms.TextInput(attrs={'class': 'forma-kiritish', 'placeholder': 'Masalan: JavaScript'})
    )
    variant_4 = forms.CharField(
        required=False,
        label="4-variant",
        widget=forms.TextInput(attrs={'class': 'forma-kiritish', 'placeholder': 'Masalan: Java'})
    )
    variant_5 = forms.CharField(
        required=False,
        label="5-variant",
        widget=forms.TextInput(attrs={'class': 'forma-kiritish', 'placeholder': 'Masalan: C++'})
    )

    def tozalangan_variantlar(self):
        variantlar = []
        for nom, qiymat in self.cleaned_data.items():
            if qiymat and qiymat.strip():
                variantlar.append(qiymat.strip())
        return variantlar