from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from atelier.datos_prueba import crear_cita, crear_veterinario

from . import servicios
from .models import Veterinario


class VeterinarioModuloTests(TestCase):
    """Pruebas unitarias del módulo Veterinarios (RF-VET)."""

    def datos(self, **extra):
        d = {"nombre": "Laura Martínez", "especialidad": "Medicina general",
             "telefono": "3001234567", "correo": "Laura@OddAtelier.com", "activo": "on"}
        d.update(extra)
        return d

    def test_crear_veterinario_valido(self):
        r = self.client.post(reverse("veterinarios:crear"), self.datos())
        self.assertEqual(r.status_code, 302)
        v = Veterinario.objects.get()
        self.assertEqual(v.correo, "laura@oddatelier.com")
        self.assertTrue(v.activo)

    def test_correo_duplicado_rechazado(self):
        crear_veterinario(correo="laura@oddatelier.com")
        r = self.client.post(reverse("veterinarios:crear"), self.datos())
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "Ya existe un veterinario con ese correo", status_code=400)

    def test_especialidad_fuera_de_lista_rechazada(self):
        r = self.client.post(reverse("veterinarios:crear"), self.datos(especialidad="Astrología"))
        self.assertEqual(r.status_code, 400)

    def test_desmarcar_activo_retira_de_disponibles(self):
        v = crear_veterinario()
        datos = self.datos(correo=v.correo)
        datos.pop("activo")
        r = self.client.post(reverse("veterinarios:editar", args=[v.pk]), datos)
        self.assertEqual(r.status_code, 302)
        v.refresh_from_db()
        self.assertFalse(v.activo)
        self.assertNotIn(v, servicios.disponibles())
        self.assertIn(v, servicios.disponibles(incluir_id=v.pk))

    def test_no_elimina_veterinario_con_citas(self):
        cita = crear_cita()
        r = self.client.post(reverse("veterinarios:eliminar", args=[cita.veterinario.pk]), follow=True)
        self.assertTrue(Veterinario.objects.filter(pk=cita.veterinario.pk).exists())
        self.assertContains(r, "desmarca")

    def test_cargar_iniciales_es_idempotente(self):
        call_command("cargar_veterinarios", stdout=StringIO())
        call_command("cargar_veterinarios", stdout=StringIO())
        self.assertEqual(Veterinario.objects.count(), 3)
        self.assertTrue(Veterinario.objects.filter(nombre="Laura Martínez", especialidad="Medicina general").exists())
