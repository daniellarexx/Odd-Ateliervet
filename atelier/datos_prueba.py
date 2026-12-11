"""Funciones de apoyo para crear datos en las pruebas automatizadas."""

from datetime import time, timedelta

from django.utils import timezone

from citas.models import Cita
from mascotas.models import Mascota
from propietarios.models import Propietario
from veterinarios.models import Veterinario

_contador = {"n": 0}


def _siguiente() -> int:
    _contador["n"] += 1
    return _contador["n"]


def crear_propietario(**datos) -> Propietario:
    n = _siguiente()
    valores = {
        "nombre": f"Propietario {n}",
        "documento": f"{10000000 + n}",
        "telefono": "3001234567",
        "correo": f"prop{n}@correo.com",
    }
    valores.update(datos)
    return Propietario.objects.create(**valores)


def crear_mascota(**datos) -> Mascota:
    n = _siguiente()
    valores = {"nombre": f"Mascota {n}", "especie": "Perro", "raza": "Criollo", "edad": "2 años"}
    valores.update(datos)
    if "propietario" not in valores:
        valores["propietario"] = crear_propietario()
    return Mascota.objects.create(**valores)


def crear_veterinario(**datos) -> Veterinario:
    n = _siguiente()
    valores = {
        "nombre": f"Veterinario {n}",
        "especialidad": "Medicina general",
        "telefono": "3019876543",
        "correo": f"vet{n}@oddatelier.com",
        "activo": True,
    }
    valores.update(datos)
    return Veterinario.objects.create(**valores)


def manana():
    return timezone.localdate() + timedelta(days=1)


def crear_cita(**datos) -> Cita:
    valores = {
        "fecha": manana(),
        "hora": time(10, 30),
        "motivo": "Consulta general",
        "estado": Cita.Estado.PENDIENTE,
    }
    valores.update(datos)
    if "mascota" not in valores:
        valores["mascota"] = crear_mascota()
    if "veterinario" not in valores:
        valores["veterinario"] = crear_veterinario()
    return Cita.objects.create(**valores)
