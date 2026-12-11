"""
Vistas base reutilizables (núcleo compartido del shell Odd Atelier).

Cada módulo (propietarios, mascotas, veterinarios) hereda de estas clases y
solo declara su modelo, formulario, plantilla y textos. La lógica común de
CRUD (paginación de 10, mensajes, respuesta 400 si hay errores, eliminación
solo por POST) queda en un único lugar.
"""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.generic import CreateView, ListView, UpdateView

REGISTROS_POR_PAGINA = 10


class VistaListaOdd(ListView):
    paginate_by = REGISTROS_POR_PAGINA
    context_object_name = "registros"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = self.request.GET.get("q", "").strip()
        ctx["total"] = ctx["paginator"].count if ctx.get("paginator") else len(ctx["registros"])
        return ctx


class _FormularioMixin:
    template_name = "atelier/formulario.html"
    url_exito = None
    mensaje_exito = "Registro guardado correctamente."
    mensaje_error = "No se pudo guardar. Revisa los errores del formulario."

    def form_valid(self, form):
        self.object = form.save()
        messages.success(self.request, self.mensaje_exito)
        return redirect(self.url_exito)

    def form_invalid(self, form):
        messages.error(self.request, self.mensaje_error)
        return self.render_to_response(self.get_context_data(form=form), status=400)


class VistaCrearOdd(_FormularioMixin, CreateView):
    pass


class VistaEditarOdd(_FormularioMixin, UpdateView):
    mensaje_error = "No se pudo actualizar. Revisa los errores del formulario."


class VistaEliminarOdd(View):
    """GET muestra la confirmación; solo POST elimina, usando el servicio del módulo."""

    model = None
    template_name = "atelier/confirmar_eliminacion.html"
    url_exito = None
    extra_context = {}

    @staticmethod
    def servicio_eliminar(objeto):  # cada módulo lo reemplaza
        raise NotImplementedError

    def get(self, request, pk):
        objeto = get_object_or_404(self.model, pk=pk)
        return render(request, self.template_name, {**self.extra_context, "objeto": objeto})

    def post(self, request, pk):
        objeto = get_object_or_404(self.model, pk=pk)
        eliminado, mensaje = self.servicio_eliminar(objeto)
        (messages.success if eliminado else messages.error)(request, mensaje)
        return redirect(self.url_exito)
