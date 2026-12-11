from atelier.vistas import (
    VistaCrearOdd,
    VistaEditarOdd,
    VistaEliminarOdd,
    VistaListaOdd,
)

from . import servicios
from .forms import VeterinarioForm
from .models import Veterinario

CONTEXTO = {"seccion_activa": "veterinarios"}


class ListaVeterinariosView(VistaListaOdd):
    template_name = "veterinarios/lista.html"
    extra_context = {**CONTEXTO, "page_title": "Veterinarios",
                     "page_description": "Equipo clínico · MySQL"}

    def get_queryset(self):
        return servicios.listar(self.request.GET.get("q", ""))


class CrearVeterinarioView(VistaCrearOdd):
    form_class = VeterinarioForm
    url_exito = "veterinarios:lista"
    mensaje_exito = "Veterinario registrado correctamente."
    extra_context = {**CONTEXTO, "page_title": "Nuevo veterinario",
                     "page_description": "Registro en MySQL",
                     "titulo": "Nuevo veterinario", "accion": "Registrar veterinario",
                     "url_cancelar": "veterinarios:lista"}


class EditarVeterinarioView(VistaEditarOdd):
    model = Veterinario
    form_class = VeterinarioForm
    url_exito = "veterinarios:lista"
    mensaje_exito = "Veterinario actualizado correctamente."
    extra_context = {**CONTEXTO, "page_title": "Editar veterinario",
                     "page_description": "Actualización en MySQL",
                     "titulo": "Editar veterinario", "accion": "Guardar cambios",
                     "url_cancelar": "veterinarios:lista"}


class EliminarVeterinarioView(VistaEliminarOdd):
    model = Veterinario
    url_exito = "veterinarios:lista"
    servicio_eliminar = staticmethod(servicios.eliminar)
    extra_context = {**CONTEXTO, "page_title": "Eliminar veterinario",
                     "page_description": "Confirmación segura (POST)",
                     "url_cancelar": "veterinarios:lista"}
