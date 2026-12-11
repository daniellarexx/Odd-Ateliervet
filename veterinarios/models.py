from django.db import models


class Veterinario(models.Model):
    """
    Integrante del equipo clínico. Campos del formulario original:
    nombre, especialidad, teléfono y correo. Se agrega 'activo' para poder
    retirar a un veterinario sin borrar su historial de citas (RN-05/RN-08).
    """

    class Especialidad(models.TextChoices):
        # Especialidades iniciales definidas en js/modules/veterinarios.js
        MEDICINA_GENERAL = "Medicina general", "Medicina general"
        CIRUGIA = "Cirugía", "Cirugía"
        DERMATOLOGIA = "Dermatología", "Dermatología"
        ODONTOLOGIA = "Odontología", "Odontología"
        CARDIOLOGIA = "Cardiología", "Cardiología"
        TRAUMATOLOGIA = "Traumatología", "Traumatología"

    nombre = models.CharField("Nombre", max_length=120)
    especialidad = models.CharField(
        "Especialidad", max_length=40, choices=Especialidad.choices
    )
    telefono = models.CharField("Teléfono", max_length=20)
    correo = models.EmailField("Correo", unique=True)
    activo = models.BooleanField("Activo", default=True)
    creado_en = models.DateTimeField("Creado en", auto_now_add=True)
    actualizado_en = models.DateTimeField("Actualizado en", auto_now=True)

    class Meta:
        ordering = ["nombre", "id"]
        verbose_name = "veterinario"
        verbose_name_plural = "veterinarios"

    def __str__(self) -> str:
        return f"{self.nombre} — {self.especialidad}"
