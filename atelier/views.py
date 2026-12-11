from django.shortcuts import render
from django.views import View

from citas import servicios as citas_servicios
from mascotas import servicios as mascotas_servicios
from propietarios import servicios as propietarios_servicios
from veterinarios import servicios as veterinarios_servicios


class InicioView(View):
    """
    Panel principal Odd Atelier (shell Django).
    Solo consume los contratos (servicios.py) de cada módulo: no conoce sus modelos.
    """

    def get(self, request):
        total_citas = citas_servicios.contar()
        recientes = citas_servicios.recientes(5)
        return render(
            request,
            "atelier/inicio.html",
            {
                "seccion_activa": "inicio",
                "page_title": "Dashboard",
                "page_description": "Resumen general de Odd Atelier Vet",
                "total_citas": total_citas,
                "total_mascotas": mascotas_servicios.contar(),
                "total_propietarios": propietarios_servicios.contar(),
                "total_veterinarios": veterinarios_servicios.contar(solo_activos=True),
                "citas_recientes": recientes,
            },
        )


class LegadoView(View):
    """
    Módulos originales HTML/JS (localStorage) que aún no se migran a MySQL:
    medicamentos y consultas. Mascotas, propietarios y veterinarios ya tienen
    módulo Django propio; sus rutas antiguas se conservan para no romper enlaces.
    """

    SECCIONES = {
        "mascotas": ("Mascotas", "Registro de pacientes (localStorage)"),
        "propietarios": ("Propietarios", "Dueños registrados (localStorage)"),
        "veterinarios": ("Veterinarios", "Equipo clínico (localStorage)"),
        "medicamentos": ("Medicamentos", "Inventario (localStorage)"),
        "consultas": ("Consultas", "Historial clínico (localStorage)"),
    }

    def get(self, request, seccion="mascotas"):
        if seccion not in self.SECCIONES:
            seccion = "mascotas"
        titulo, desc = self.SECCIONES[seccion]
        return render(
            request,
            "atelier/legado.html",
            {
                "seccion_activa": seccion,
                "page_title": titulo,
                "page_description": desc,
                "seccion_legado": seccion,
            },
        )
