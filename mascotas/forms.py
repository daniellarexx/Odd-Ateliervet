from django import forms

from atelier.formularios import FormularioOdd
from propietarios import servicios as propietarios_servicios

from .models import Mascota


class MascotaForm(FormularioOdd):
    class Meta:
        model = Mascota
        fields = ["nombre", "especie", "raza", "edad", "propietario"]
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Nombre de la mascota"}),
            "raza": forms.TextInput(attrs={"placeholder": "Raza"}),
            "edad": forms.TextInput(attrs={"placeholder": "Ej: 2 años"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Integración: las opciones vienen del contrato del módulo Propietarios.
        self.fields["propietario"].queryset = propietarios_servicios.opciones()
        self.fields["propietario"].empty_label = "Seleccionar propietario"
        self.fields["especie"].choices = [("", "Seleccionar")] + list(Mascota.Especie.choices)

    def clean_nombre(self):
        return " ".join(self.cleaned_data["nombre"].split())
