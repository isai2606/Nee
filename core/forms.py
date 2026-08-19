from django import forms
from .models import Especialista, Comentario


class EspecialistaForm(forms.ModelForm):
    class Meta:
        model = Especialista
        fields = ["nombre", "especialidad", "comuna", "telefono", "atiende_fonasa", "atiende_isapre"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "especialidad": forms.Select(attrs={"class": "form-select"}),
            "comuna": forms.TextInput(attrs={"class": "form-control"}),
            "telefono": forms.TextInput(attrs={"class": "form-control"}),
        }


class ComentarioForm(forms.ModelForm):
    class Meta:
        model = Comentario
        fields = ["texto"]
        widgets = {
            "texto": forms.Textarea(attrs={
                "class": "form-control", "rows": 3,
                "placeholder": "Cuenta tu experiencia o pide ayuda sobre esta situación..."
            }),
        }
