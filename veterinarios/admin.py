from django.contrib import admin

from .models import Veterinario


@admin.register(Veterinario)
class VeterinarioAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "especialidad", "telefono", "correo", "activo")
    list_filter = ("especialidad", "activo")
    search_fields = ("nombre", "correo")
