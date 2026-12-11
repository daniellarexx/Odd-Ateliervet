from atelier.vistas import (
    VistaCrearOdd,
    VistaEditarOdd,
    VistaEliminarOdd,
    VistaListaOdd,
)

from . import servicios
from .forms import MascotaForm
from .models import Mascota

CONTEXTO = {"seccion_activa": "mascotas"}


class ListaMascotasView(VistaListaOdd):
    template_name = "mascotas/lista.html"
    extra_context = {**CONTEXTO, "page_title": "Mascotas",
                     "page_description": "Registro de pacientes · MySQL"}

    def get_queryset(self):
        return servicios.listar(self.request.GET.get("q", ""))


class CrearMascotaView(VistaCrearOdd):
    form_class = MascotaForm
    url_exito = "mascotas:lista"
    mensaje_exito = "Mascota registrada correctamente."
    extra_context = {**CONTEXTO, "page_title": "Nueva mascota",
                     "page_description": "Registro en MySQL",
                     "titulo": "Nueva mascota", "accion": "Registrar mascota",
                     "url_cancelar": "mascotas:lista"}


class EditarMascotaView(VistaEditarOdd):
    model = Mascota
    form_class = MascotaForm
    url_exito = "mascotas:lista"
    mensaje_exito = "Mascota actualizada correctamente."
    extra_context = {**CONTEXTO, "page_title": "Editar mascota",
                     "page_description": "Actualización en MySQL",
                     "titulo": "Editar mascota", "accion": "Guardar cambios",
                     "url_cancelar": "mascotas:lista"}


class EliminarMascotaView(VistaEliminarOdd):
    model = Mascota
    url_exito = "mascotas:lista"
    servicio_eliminar = staticmethod(servicios.eliminar)
    extra_context = {**CONTEXTO, "page_title": "Eliminar mascota",
                     "page_description": "Confirmación segura (POST)",
                     "url_cancelar": "mascotas:lista"}
