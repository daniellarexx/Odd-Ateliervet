from django.contrib import admin

from .models import Propietario


@admin.register(Propietario)
class PropietarioAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "documento", "telefono", "correo")
    search_fields = ("nombre", "documento", "correo")
