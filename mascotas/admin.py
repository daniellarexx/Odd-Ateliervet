from django.contrib import admin

from .models import Mascota


@admin.register(Mascota)
class MascotaAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "especie", "raza", "edad", "propietario")
    list_filter = ("especie",)
    search_fields = ("nombre", "raza", "propietario__nombre")
