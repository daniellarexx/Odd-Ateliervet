from atelier.vistas import (
    VistaCrearOdd,
    VistaEditarOdd,
    VistaEliminarOdd,
    VistaListaOdd,
)

from . import servicios
from .forms import PropietarioForm
from .models import Propietario

CONTEXTO = {"seccion_activa": "propietarios"}


class ListaPropietariosView(VistaListaOdd):
    template_name = "propietarios/lista.html"
    extra_context = {**CONTEXTO, "page_title": "Propietarios",
                     "page_description": "Dueños registrados · MySQL"}

    def get_queryset(self):
        return servicios.listar(self.request.GET.get("q", ""))


class CrearPropietarioView(VistaCrearOdd):
    form_class = PropietarioForm
    url_exito = "propietarios:lista"
    mensaje_exito = "Propietario registrado correctamente."
    extra_context = {**CONTEXTO, "page_title": "Nuevo propietario",
                     "page_description": "Registro en MySQL",
                     "titulo": "Nuevo propietario", "accion": "Registrar propietario",
                     "url_cancelar": "propietarios:lista"}


class EditarPropietarioView(VistaEditarOdd):
    model = Propietario
    form_class = PropietarioForm
    url_exito = "propietarios:lista"
    mensaje_exito = "Propietario actualizado correctamente."
    extra_context = {**CONTEXTO, "page_title": "Editar propietario",
                     "page_description": "Actualización en MySQL",
                     "titulo": "Editar propietario", "accion": "Guardar cambios",
                     "url_cancelar": "propietarios:lista"}


class EliminarPropietarioView(VistaEliminarOdd):
    model = Propietario
    url_exito = "propietarios:lista"
    servicio_eliminar = staticmethod(servicios.eliminar)
    extra_context = {**CONTEXTO, "page_title": "Eliminar propietario",
                     "page_description": "Confirmación segura (POST)",
                     "url_cancelar": "propietarios:lista"}
