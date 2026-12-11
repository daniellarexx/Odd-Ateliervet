"""
Contrato público del módulo Mascotas.

Citas y el dashboard usan estas funciones en lugar de consultar el modelo.
"""

from django.db.models import Count, Q, QuerySet

from .models import Mascota


def listar(busqueda: str = "") -> QuerySet:
    qs = Mascota.objects.select_related("propietario").annotate(
        total_citas=Count("citas")
    )
    busqueda = (busqueda or "").strip()
    if busqueda:
        qs = qs.filter(
            Q(nombre__icontains=busqueda)
            | Q(especie__icontains=busqueda)
            | Q(raza__icontains=busqueda)
            | Q(propietario__nombre__icontains=busqueda)
        )
    return qs


def opciones() -> QuerySet:
    """Mascotas para el select de Citas (muestra también el propietario)."""
    return Mascota.objects.select_related("propietario").order_by("nombre")


def contar() -> int:
    return Mascota.objects.count()


def eliminar(mascota: Mascota) -> tuple[bool, str]:
    """RN-08: no se elimina una mascota que tiene citas (historial clínico)."""
    total = mascota.citas.count()
    if total:
        return (
            False,
            f"No se puede eliminar a {mascota.nombre}: tiene {total} "
            f"cita{'s' if total != 1 else ''} en la agenda.",
        )
    nombre = mascota.nombre
    mascota.delete()
    return True, f"Mascota {nombre} eliminada correctamente."
