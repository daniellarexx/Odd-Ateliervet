from django.db import models


class Propietario(models.Model):
    """
    Dueño de una o varias mascotas.
    Mismos campos que el formulario original (Index.html):
    nombre, documento, teléfono y correo.
    """

    nombre = models.CharField("Nombre", max_length=120)
    documento = models.CharField("Documento", max_length=20, unique=True)
    # blank=True solo para admitir registros migrados desde citas antiguas;
    # el formulario los exige (RN-01).
    telefono = models.CharField("Teléfono", max_length=20, blank=True)
    correo = models.EmailField("Correo", blank=True)
    creado_en = models.DateTimeField("Creado en", auto_now_add=True)
    actualizado_en = models.DateTimeField("Actualizado en", auto_now=True)

    class Meta:
        ordering = ["nombre", "id"]
        verbose_name = "propietario"
        verbose_name_plural = "propietarios"

    def __str__(self) -> str:
        return f"{self.nombre} ({self.documento})"
