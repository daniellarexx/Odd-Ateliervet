import re

from django import forms

from atelier.formularios import FormularioOdd

from .models import Veterinario


class VeterinarioForm(FormularioOdd):
    class Meta:
        model = Veterinario
        fields = ["nombre", "especialidad", "telefono", "correo", "activo"]
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Nombre completo"}),
            "telefono": forms.TextInput(attrs={"placeholder": "Ej: 3001234567", "type": "tel"}),
            "correo": forms.EmailInput(attrs={"placeholder": "correo@oddatelier.com"}),
        }
        error_messages = {
            "correo": {
                "unique": "Ya existe un veterinario con ese correo.",
                "invalid": "Escribe un correo electrónico válido.",
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["especialidad"].choices = [("", "Seleccionar especialidad")] + list(
            Veterinario.Especialidad.choices
        )
        # Una casilla desmarcada llega vacía: "activo" no puede ser obligatorio.
        self.fields["activo"].required = False
        self.fields["activo"].widget.attrs["class"] = "form-check"

    def clean_nombre(self):
        return " ".join(self.cleaned_data["nombre"].split())

    def clean_correo(self):
        return self.cleaned_data["correo"].strip().lower()

    def clean_telefono(self):
        tel = re.sub(r"[\s\-()+]", "", self.cleaned_data["telefono"])
        if not re.fullmatch(r"\d{7,15}", tel):
            raise forms.ValidationError(
                "El teléfono debe tener solo números (entre 7 y 15 dígitos)."
            )
        return tel
