from django.db import models


class Mascota(models.Model):
    """
    Paciente de la clínica. Campos tomados del formulario original:
    nombre, especie (lista cerrada), raza, edad (texto, ej. "2 años")
    y propietario (ahora relación real con el módulo Propietarios).
    """

    class Especie(models.TextChoices):
        # Mismas opciones del <select id="mascota-especie"> de Index.html
        PERRO = "Perro", "Perro"
        GATO = "Gato", "Gato"
        AVE = "Ave", "Ave"
        CONEJO = "Conejo", "Conejo"
        OTRO = "Otro", "Otro"

    nombre = models.CharField("Nombre", max_length=120)
    especie = models.CharField("Especie", max_length=20, choices=Especie.choices)
    raza = models.CharField("Raza", max_length=80)
    edad = models.CharField("Edad", max_length=30, help_text="Ej: 2 años")
    propietario = models.ForeignKey(
        "propietarios.Propietario",
        on_delete=models.PROTECT,  # RN-08: integridad referencial
        related_name="mascotas",
        verbose_name="Propietario",
    )
    creado_en = models.DateTimeField("Creado en", auto_now_add=True)
    actualizado_en = models.DateTimeField("Actualizado en", auto_now=True)

    class Meta:
        ordering = ["nombre", "id"]
        verbose_name = "mascota"
        verbose_name_plural = "mascotas"
        constraints = [
            # RN-10: un propietario no puede tener dos mascotas con el mismo nombre.
            models.UniqueConstraint(
                fields=["propietario", "nombre"],
                name="mascota_nombre_unico_por_propietario",
                violation_error_message=(
                    "Este propietario ya tiene una mascota registrada con ese nombre."
                ),
            )
        ]

    def __str__(self) -> str:
        return f"{self.nombre} — {self.propietario.nombre}"
