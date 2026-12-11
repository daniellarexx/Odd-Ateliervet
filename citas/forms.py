from django import forms

from atelier.formularios import FormularioOdd
from mascotas import servicios as mascotas_servicios
from veterinarios import servicios as veterinarios_servicios

from . import servicios
from .models import Cita


class CitaForm(FormularioOdd):
    class Meta:
        model = Cita
        fields = ["mascota", "veterinario", "fecha", "hora", "motivo", "estado"]
        widgets = {
            "fecha": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "hora": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "motivo": forms.TextInput(
                attrs={"placeholder": "Consulta general, vacunación, etc."}
            ),
        }
        error_messages = {
            "mascota": {
                "required": "La mascota es obligatoria.",
                "invalid_choice": "Selecciona una mascota válida.",
            },
            "veterinario": {
                "required": "El veterinario es obligatorio.",
                "invalid_choice": "Selecciona un veterinario activo.",
            },
            "fecha": {"required": "La fecha de la cita es obligatoria."},
            "hora": {"required": "La hora de la cita es obligatoria."},
            "motivo": {
                "required": "El motivo o servicio es obligatorio.",
                "max_length": "El motivo no puede superar 255 caracteres.",
            },
            "estado": {"required": "Selecciona un estado para la cita."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Guardamos los valores originales antes de que el formulario los cambie.
        self._original = None
        if self.instance.pk:
            self._original = Cita(
                pk=self.instance.pk,
                fecha=self.instance.fecha,
                hora=self.instance.hora,
                veterinario_id=self.instance.veterinario_id,
            )
        # Integración: las opciones vienen de los contratos de otros módulos.
        self.fields["mascota"].queryset = mascotas_servicios.opciones()
        self.fields["mascota"].empty_label = "Seleccionar mascota"
        self.fields["mascota"].label_from_instance = (
            lambda m: f"{m.nombre} ({m.especie}) — {m.propietario.nombre}"
        )
        self.fields["veterinario"].queryset = veterinarios_servicios.disponibles(
            incluir_id=self.instance.veterinario_id
        )
        self.fields["veterinario"].empty_label = "Seleccionar veterinario"
        self.fields["fecha"].input_formats = ["%Y-%m-%d"]
        self.fields["hora"].input_formats = ["%H:%M", "%H:%M:%S"]

    def clean_motivo(self):
        return " ".join(self.cleaned_data["motivo"].split())

    def clean(self):
        datos = super().clean()
        requeridos = ("mascota", "veterinario", "fecha", "hora", "estado")
        if all(datos.get(c) for c in requeridos):
            errores = servicios.validar_reglas_agenda(
                mascota=datos["mascota"],
                veterinario=datos["veterinario"],
                fecha=datos["fecha"],
                hora=datos["hora"],
                estado=datos["estado"],
                cita=self._original,
            )
            for campo, mensaje in errores.items():
                self.add_error(campo, mensaje)
        return datos
