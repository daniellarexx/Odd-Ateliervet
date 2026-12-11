from django.contrib import admin

from .models import Cita


@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "mascota",
        "veterinario",
        "fecha",
        "hora",
        "estado",
        "motivo",
    )
    list_filter = ("estado", "fecha", "veterinario")
    search_fields = ("mascota__nombre", "mascota__propietario__nombre", "motivo")
    ordering = ("-fecha", "-hora")
