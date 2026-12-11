import re

from django import forms

from atelier.formularios import FormularioOdd

from .models import Propietario


class PropietarioForm(FormularioOdd):
    class Meta:
        model = Propietario
        fields = ["nombre", "documento", "telefono", "correo"]
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Nombre completo"}),
            "documento": forms.TextInput(attrs={"placeholder": "Número de documento"}),
            "telefono": forms.TextInput(attrs={"placeholder": "Ej: 3001234567", "type": "tel"}),
            "correo": forms.EmailInput(attrs={"placeholder": "correo@ejemplo.com"}),
        }
        error_messages = {
            "documento": {"unique": "Ya existe un propietario con ese documento."},
            "correo": {"invalid": "Escribe un correo electrónico válido."},
        }

    def clean_nombre(self):
        return " ".join(self.cleaned_data["nombre"].split())

    def clean_documento(self):
        # RN-06: documento numérico de 5 a 15 dígitos (sin puntos ni espacios).
        doc = re.sub(r"[.\s]", "", self.cleaned_data["documento"])
        if not re.fullmatch(r"\d{5,15}", doc):
            raise forms.ValidationError(
                "El documento debe tener solo números (entre 5 y 15 dígitos)."
            )
        return doc

    def clean_telefono(self):
        # RN-06: teléfono numérico de 7 a 15 dígitos.
        tel = re.sub(r"[\s\-()+]", "", self.cleaned_data["telefono"])
        if not re.fullmatch(r"\d{7,15}", tel):
            raise forms.ValidationError(
                "El teléfono debe tener solo números (entre 7 y 15 dígitos)."
            )
        return tel
