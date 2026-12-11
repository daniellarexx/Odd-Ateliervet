"""
Contrato público del módulo Propietarios.

Los demás módulos (mascotas, citas, atelier) usan SOLO estas funciones;
no consultan el modelo Propietario directamente. Así, si cambia la forma
interna de guardar propietarios, los otros módulos no se ven afectados.
"""

from django.db.models import Count, Q, QuerySet

from .models import Propietario


def listar(busqueda: str = "") -> QuerySet:
    """Propietarios ordenados por nombre; filtra por nombre, documento o correo."""
    qs = Propietario.objects.annotate(total_mascotas=Count("mascotas"))
    busqueda = (busqueda or "").strip()
    if busqueda:
        qs = qs.filter(
            Q(nombre__icontains=busqueda)
            | Q(documento__icontains=busqueda)
            | Q(correo__icontains=busqueda)
        )
    return qs


def opciones() -> QuerySet:
    """Propietarios disponibles para los selects de otros módulos."""
    return Propietario.objects.order_by("nombre")


def contar() -> int:
    return Propietario.objects.count()


def eliminar(propietario: Propietario) -> tuple[bool, str]:
    """
    RN-08: no se elimina un propietario que todavía tiene mascotas.
    Devuelve (eliminado, mensaje) para que la vista solo muestre el resultado.
    """
    total = propietario.mascotas.count()
    if total:
        return (
            False,
            f"No se puede eliminar a {propietario.nombre}: tiene {total} "
            f"mascota{'s' if total != 1 else ''} registrada{'s' if total != 1 else ''}.",
        )
    nombre = propietario.nombre
    propietario.delete()
    return True, f"Propietario {nombre} eliminado correctamente."
