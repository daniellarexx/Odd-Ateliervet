"""
Contrato público del módulo Veterinarios.
"""

from django.db.models import Count, Q, QuerySet

from .models import Veterinario

# Datos iniciales tomados de cargarVeterinariosIniciales() (js/modules/veterinarios.js)
VETERINARIOS_INICIALES = [
    {"nombre": "Laura Martínez", "especialidad": "Medicina general",
     "telefono": "3001234567", "correo": "laura@oddatelier.com"},
    {"nombre": "Carlos Rodríguez", "especialidad": "Cirugía",
     "telefono": "3019876543", "correo": "carlos@oddatelier.com"},
    {"nombre": "Valentina Gómez", "especialidad": "Dermatología",
     "telefono": "3154567890", "correo": "valentina@oddatelier.com"},
]


def listar(busqueda: str = "") -> QuerySet:
    qs = Veterinario.objects.annotate(total_citas=Count("citas"))
    busqueda = (busqueda or "").strip()
    if busqueda:
        qs = qs.filter(
            Q(nombre__icontains=busqueda)
            | Q(especialidad__icontains=busqueda)
            | Q(correo__icontains=busqueda)
        )
    return qs


def disponibles(incluir_id: int | None = None) -> QuerySet:
    """
    RN-05: solo los veterinarios activos pueden recibir citas nuevas.
    incluir_id permite conservar, al editar, el veterinario que la cita ya tenía.
    """
    filtro = Q(activo=True)
    if incluir_id:
        filtro |= Q(pk=incluir_id)
    return Veterinario.objects.filter(filtro).order_by("nombre")


def esta_activo(veterinario: Veterinario) -> bool:
    return bool(veterinario and veterinario.activo)


def contar(solo_activos: bool = False) -> int:
    qs = Veterinario.objects.all()
    if solo_activos:
        qs = qs.filter(activo=True)
    return qs.count()


def cargar_iniciales() -> int:
    """Crea los veterinarios iniciales si no existen. Devuelve cuántos creó."""
    creados = 0
    for datos in VETERINARIOS_INICIALES:
        _, nuevo = Veterinario.objects.get_or_create(
            correo=datos["correo"], defaults=datos
        )
        creados += int(nuevo)
    return creados


def eliminar(veterinario: Veterinario) -> tuple[bool, str]:
    """RN-08: un veterinario con citas no se borra; se debe marcar como inactivo."""
    total = veterinario.citas.count()
    if total:
        return (
            False,
            f"No se puede eliminar a {veterinario.nombre}: tiene {total} "
            f"cita{'s' if total != 1 else ''}. Edítalo y desmarca «Activo» "
            "para retirarlo de la agenda.",
        )
    nombre = veterinario.nombre
    veterinario.delete()
    return True, f"Veterinario {nombre} eliminado correctamente."
