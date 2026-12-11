from datetime import time, timedelta
from importlib import import_module

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase
from django.urls import reverse

from citas.models import Cita
from mascotas.models import Mascota
from propietarios.models import Propietario
from veterinarios.models import Veterinario

from .datos_prueba import crear_cita, crear_veterinario, manana


class ShellAtelierTests(TestCase):
    """Pruebas del módulo de presentación (shell Odd Atelier)."""

    def test_inicio_muestra_totales_de_los_modulos(self):
        crear_cita()
        crear_veterinario(activo=False)
        r = self.client.get(reverse("atelier:inicio"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context["total_citas"], 1)
        self.assertEqual(r.context["total_mascotas"], 1)
        self.assertEqual(r.context["total_propietarios"], 1)
        self.assertEqual(r.context["total_veterinarios"], 1)  # solo activos

    def test_menu_enlaza_todos_los_modulos(self):
        r = self.client.get(reverse("atelier:inicio"))
        for url in ["citas:lista", "mascotas:lista", "propietarios:lista", "veterinarios:lista"]:
            self.assertContains(r, f'href="{reverse(url)}"')
        self.assertContains(r, reverse("atelier:legado", args=["medicamentos"]))
        self.assertContains(r, reverse("atelier:legado", args=["consultas"]))

    def test_modulos_legado_siguen_disponibles(self):
        for seccion in ["medicamentos", "consultas", "mascotas"]:
            r = self.client.get(reverse("atelier:legado", args=[seccion]))
            self.assertEqual(r.status_code, 200)
        r = self.client.get(reverse("atelier:legado", args=["inexistente"]))
        self.assertEqual(r.context["seccion_legado"], "mascotas")

    def test_todas_las_pantallas_responden(self):
        cita = crear_cita()
        urls = [
            reverse("atelier:inicio"),
            reverse("citas:lista"), reverse("citas:crear"),
            reverse("citas:editar", args=[cita.pk]), reverse("citas:eliminar", args=[cita.pk]),
            reverse("mascotas:lista"), reverse("mascotas:crear"),
            reverse("mascotas:editar", args=[cita.mascota.pk]),
            reverse("propietarios:lista"), reverse("propietarios:crear"),
            reverse("propietarios:editar", args=[cita.propietario.pk]),
            reverse("veterinarios:lista"), reverse("veterinarios:crear"),
            reverse("veterinarios:editar", args=[cita.veterinario.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_registro_inexistente_devuelve_404(self):
        for nombre in ["citas:editar", "mascotas:editar", "propietarios:editar", "veterinarios:editar"]:
            self.assertEqual(self.client.get(reverse(nombre, args=[99999])).status_code, 404)


class BajoAcoplamientoTests(TestCase):
    """Verifica que los módulos se comuniquen por sus contratos (servicios.py)."""

    def test_modulos_consumidores_no_importan_modelos_ajenos(self):
        reglas = {
            "atelier.views": ["citas.models", "mascotas.models", "propietarios.models", "veterinarios.models"],
            "citas.forms": ["mascotas.models", "veterinarios.models", "propietarios.models"],
            "citas.servicios": ["mascotas.models", "veterinarios.models", "propietarios.models"],
            "mascotas.forms": ["propietarios.models"],
        }
        for modulo, prohibidos in reglas.items():
            codigo = open(import_module(modulo).__file__, encoding="utf-8").read()
            for prohibido in prohibidos:
                with self.subTest(modulo=modulo, prohibido=prohibido):
                    self.assertNotIn(f"from {prohibido}", codigo)
                    self.assertNotIn(f"import {prohibido}", codigo)


class FlujoIntegracionTests(TestCase):
    """Prueba de integración de punta a punta, solo con peticiones HTTP."""

    def test_flujo_completo_propietario_mascota_veterinario_cita(self):
        c = self.client
        c.post(reverse("propietarios:crear"), {
            "nombre": "Ana Pérez", "documento": "1020304050",
            "telefono": "3001234567", "correo": "ana@correo.com"})
        ana = Propietario.objects.get(documento="1020304050")

        c.post(reverse("mascotas:crear"), {
            "nombre": "Luna", "especie": "Gato", "raza": "Angora",
            "edad": "3 años", "propietario": ana.pk})
        luna = Mascota.objects.get(nombre="Luna")

        c.post(reverse("veterinarios:crear"), {
            "nombre": "Laura Martínez", "especialidad": "Medicina general",
            "telefono": "3001234567", "correo": "laura@oddatelier.com", "activo": "on"})
        laura = Veterinario.objects.get(correo="laura@oddatelier.com")

        r = c.post(reverse("citas:crear"), {
            "mascota": luna.pk, "veterinario": laura.pk,
            "fecha": manana().isoformat(), "hora": "10:00",
            "motivo": "Vacunación", "estado": "Pendiente"}, follow=True)
        self.assertContains(r, "La cita se registró correctamente.")
        cita = Cita.objects.get()
        self.assertEqual(cita.propietario, ana)

        # La cita aparece en el dashboard con datos de los tres módulos
        inicio = c.get(reverse("atelier:inicio"))
        for texto in ["Luna", "Ana Pérez", "Laura Martínez"]:
            self.assertContains(inicio, texto)

        # Integridad: no se puede borrar la mascota ni el propietario mientras haya relación
        c.post(reverse("mascotas:eliminar", args=[luna.pk]))
        c.post(reverse("propietarios:eliminar", args=[ana.pk]))
        self.assertTrue(Mascota.objects.filter(pk=luna.pk).exists())
        self.assertTrue(Propietario.objects.filter(pk=ana.pk).exists())

        # Al eliminar la cita, ya se puede eliminar la mascota y luego el propietario
        c.post(reverse("citas:eliminar", args=[cita.pk]))
        c.post(reverse("mascotas:eliminar", args=[luna.pk]))
        c.post(reverse("propietarios:eliminar", args=[ana.pk]))
        self.assertFalse(Propietario.objects.exists())


class MigracionCitasAntiguasTests(TransactionTestCase):
    """La migración 0002 convierte las citas antiguas (texto) sin perder ninguna."""

    antes = [("citas", "0001_initial"), ("mascotas", "0001_initial"),
             ("propietarios", "0001_initial"), ("veterinarios", "0001_initial")]
    despues = [("citas", "0002_integracion_modulos")]

    def test_migracion_conserva_citas_y_crea_relaciones(self):
        executor = MigrationExecutor(connection)
        executor.migrate(self.antes)
        apps_viejas = executor.loader.project_state(self.antes).apps
        CitaVieja = apps_viejas.get_model("citas", "Cita")
        for mascota, hora in [("Luna", 9), ("Luna", 10), ("Rocky", 11)]:
            CitaVieja.objects.create(propietario="Ana Pérez", mascota=mascota,
                                     fecha=manana(), hora=time(hora, 0),
                                     motivo="Control", estado="Pendiente")
        CitaVieja.objects.create(propietario="Carlos Ruiz", mascota="Max",
                                 fecha=manana(), hora=time(12, 0),
                                 motivo="Vacuna", estado="Atendida")

        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate(self.despues)
        apps_nuevas = executor.loader.project_state(self.despues).apps
        Cita2 = apps_nuevas.get_model("citas", "Cita")
        Prop2 = apps_nuevas.get_model("propietarios", "Propietario")
        Masc2 = apps_nuevas.get_model("mascotas", "Mascota")

        self.assertEqual(Cita2.objects.count(), 4)
        self.assertEqual(Prop2.objects.count(), 2)          # Ana y Carlos, sin duplicar
        self.assertEqual(Masc2.objects.count(), 3)          # Luna, Rocky, Max
        self.assertEqual(Masc2.objects.get(nombre="Luna").propietario.nombre, "Ana Pérez")
        self.assertTrue(Prop2.objects.get(nombre="Carlos Ruiz").documento.startswith("MIG-"))

        # Deja la base en el estado más reciente para las demás pruebas
        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate(executor.loader.graph.leaf_nodes())
