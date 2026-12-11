from django.db import models


class Cita(models.Model):
    """
    Cita veterinaria persistida en MySQL.

    Integración con otros módulos:
      - mascota      → módulo Mascotas (y por medio de ella, el Propietario)
      - veterinario  → módulo Veterinarios
    """

    class Estado(models.TextChoices):
        PENDIENTE = "Pendiente", "Pendiente"
        CONFIRMADA = "Confirmada", "Confirmada"
        ATENDIDA = "Atendida", "Atendida"
        CANCELADA = "Cancelada", "Cancelada"

    # Estados que ocupan un espacio en la agenda (RN-03 y RN-04).
    ESTADOS_ACTIVOS = (Estado.PENDIENTE, Estado.CONFIRMADA)

    mascota = models.ForeignKey(
        "mascotas.Mascota",
        on_delete=models.PROTECT,
        related_name="citas",
        verbose_name="Mascota",
    )
    # null=True solo para las citas creadas antes de este módulo (no tenían
    # veterinario). El formulario lo exige para toda cita nueva o editada.
    veterinario = models.ForeignKey(
        "veterinarios.Veterinario",
        on_delete=models.PROTECT,
        related_name="citas",
        verbose_name="Veterinario",
        null=True,
        blank=True,
    )
    fecha = models.DateField("Fecha")
    hora = models.TimeField("Hora")
    motivo = models.CharField("Motivo / servicio", max_length=255)
    estado = models.CharField(
        "Estado",
        max_length=20,
        choices=Estado.choices,
        default=Estado.PENDIENTE,
    )
    creada_en = models.DateTimeField("Creada en", auto_now_add=True)
    actualizada_en = models.DateTimeField("Actualizada en", auto_now=True)

    class Meta:
        ordering = ["-fecha", "-hora", "-id"]
        verbose_name = "cita"
        verbose_name_plural = "citas"
        indexes = [
            models.Index(fields=["fecha", "hora"], name="cita_fecha_hora_idx"),
        ]

    @property
    def propietario(self):
        """El propietario se obtiene de la mascota: no se guarda dos veces."""
        return self.mascota.propietario

    @property
    def esta_activa(self) -> bool:
        return self.estado in self.ESTADOS_ACTIVOS

    def __str__(self) -> str:
        return f"{self.mascota.nombre} — {self.fecha} {self.hora}"
