"""
Contrato público y reglas de negocio del módulo Citas.

- Las vistas y el formulario NO contienen reglas de agenda: llaman a
  validar_reglas_agenda().
- El dashboard (atelier) solo usa contar() y recientes().
- Para conocer veterinarios activos se usa el contrato del módulo
  Veterinarios (bajo acoplamiento).
"""

from datetime import date, datetime, time

from django.db.models import Q, QuerySet
from django.utils import timezone

from veterinarios import servicios as veterinarios_servicios

from .models import Cita

REGISTROS_POR_PAGINA = 10
ESTADOS_INICIALES = (Cita.Estado.PENDIENTE, Cita.Estado.CONFIRMADA)


def listar(busqueda: str = "") -> QuerySet:
    qs = Cita.objects.select_related("mascota__propietario", "veterinario")
    busqueda = (busqueda or "").strip()
    if busqueda:
        qs = qs.filter(
            Q(mascota__nombre__icontains=busqueda)
            | Q(mascota__propietario__nombre__icontains=busqueda)
            | Q(veterinario__nombre__icontains=busqueda)
            | Q(motivo__icontains=busqueda)
            | Q(estado__icontains=busqueda)
        )
    return qs


def contar() -> int:
    return Cita.objects.count()


def recientes(cantidad: int = 5) -> QuerySet:
    return listar()[:cantidad]


def validar_reglas_agenda(
    *,
    mascota,
    veterinario,
    fecha: date,
    hora: time,
    estado: str,
    cita: Cita | None = None,
) -> dict[str, str]:
    """
    Aplica las reglas de negocio de la agenda. Devuelve {campo: mensaje};
    un diccionario vacío significa que la cita cumple todas las reglas.
    'cita' es la instancia original cuando se está editando.
    """
    errores: dict[str, str] = {}
    es_nueva = cita is None or cita.pk is None
    activa = estado in Cita.ESTADOS_ACTIVOS
    cambia_horario = es_nueva or (cita.fecha, cita.hora) != (fecha, hora)
    cambia_veterinario = es_nueva or cita.veterinario_id != getattr(veterinario, "pk", None)

    # RN-12: una cita nueva solo puede nacer Pendiente o Confirmada.
    if es_nueva and estado not in ESTADOS_INICIALES:
        errores["estado"] = "Una cita nueva solo puede registrarse como Pendiente o Confirmada."

    # RN-02: no se agenda en una fecha u hora que ya pasó.
    if activa and cambia_horario:
        momento = timezone.make_aware(datetime.combine(fecha, hora))
        if momento < timezone.now():
            errores["fecha"] = "No se puede agendar una cita en una fecha u hora que ya pasó."

    # RN-05: solo veterinarios activos reciben citas nuevas o reasignadas.
    if veterinario and cambia_veterinario and not veterinarios_servicios.esta_activo(veterinario):
        errores["veterinario"] = "El veterinario seleccionado está inactivo."

    if activa:
        ocupadas = Cita.objects.filter(
            fecha=fecha, hora=hora, estado__in=Cita.ESTADOS_ACTIVOS
        )
        if cita and cita.pk:
            ocupadas = ocupadas.exclude(pk=cita.pk)

        # RN-03: un veterinario no atiende dos citas activas al mismo tiempo.
        if veterinario and ocupadas.filter(veterinario=veterinario).exists():
            errores["hora"] = f"{veterinario.nombre} ya tiene una cita activa en esa fecha y hora."

        # RN-04: una mascota no puede tener dos citas activas al mismo tiempo.
        if mascota and ocupadas.filter(mascota=mascota).exists():
            errores["mascota"] = f"{mascota.nombre} ya tiene una cita activa en esa fecha y hora."

    return errores


def eliminar(cita: Cita) -> tuple[bool, str]:
    cita.delete()
    return True, "La cita se eliminó correctamente."
