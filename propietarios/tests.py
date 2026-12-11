from django.test import TestCase
from django.urls import reverse

from atelier.datos_prueba import crear_mascota, crear_propietario

from . import servicios
from .models import Propietario


class PropietarioModuloTests(TestCase):
    """Pruebas unitarias del módulo Propietarios (RF-PRO)."""

    def datos_validos(self, **extra):
        datos = {
            "nombre": "  Ana   Pérez ",
            "documento": "1.020.304.050",
            "telefono": "300 123 4567",
            "correo": "ana@correo.com",
        }
        datos.update(extra)
        return datos

    def test_crear_propietario_valido_normaliza_datos(self):
        r = self.client.post(reverse("propietarios:crear"), self.datos_validos())
        self.assertRedirects(r, reverse("propietarios:lista"))
        p = Propietario.objects.get()
        self.assertEqual(p.nombre, "Ana Pérez")
        self.assertEqual(p.documento, "1020304050")
        self.assertEqual(p.telefono, "3001234567")

    def test_campos_obligatorios(self):
        r = self.client.post(reverse("propietarios:crear"), {})
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "es obligatorio", status_code=400)
        self.assertEqual(Propietario.objects.count(), 0)

    def test_documento_duplicado_rechazado(self):
        crear_propietario(documento="1020304050")
        r = self.client.post(reverse("propietarios:crear"), self.datos_validos())
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "Ya existe un propietario con ese documento", status_code=400)

    def test_documento_y_telefono_no_numericos_rechazados(self):
        r = self.client.post(
            reverse("propietarios:crear"),
            self.datos_validos(documento="ABC123", telefono="tel"),
        )
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "El documento debe tener solo números", status_code=400)
        self.assertContains(r, "El teléfono debe tener solo números", status_code=400)

    def test_editar_propietario(self):
        p = crear_propietario()
        r = self.client.post(
            reverse("propietarios:editar", args=[p.pk]),
            self.datos_validos(documento=p.documento, nombre="Nuevo Nombre"),
        )
        self.assertEqual(r.status_code, 302)
        p.refresh_from_db()
        self.assertEqual(p.nombre, "Nuevo Nombre")

    def test_no_elimina_propietario_con_mascotas(self):
        p = crear_propietario()
        crear_mascota(propietario=p)
        r = self.client.post(reverse("propietarios:eliminar", args=[p.pk]), follow=True)
        self.assertTrue(Propietario.objects.filter(pk=p.pk).exists())
        self.assertContains(r, "No se puede eliminar")

    def test_elimina_propietario_sin_mascotas_solo_con_post(self):
        p = crear_propietario()
        self.client.get(reverse("propietarios:eliminar", args=[p.pk]))
        self.assertTrue(Propietario.objects.filter(pk=p.pk).exists())
        self.client.post(reverse("propietarios:eliminar", args=[p.pk]))
        self.assertFalse(Propietario.objects.filter(pk=p.pk).exists())

    def test_paginacion_y_busqueda(self):
        for i in range(12):
            crear_propietario(nombre=f"Cliente {i:02d}")
        crear_propietario(nombre="Zoe Buscada")
        r1 = self.client.get(reverse("propietarios:lista"))
        self.assertEqual(len(r1.context["registros"]), 10)
        r2 = self.client.get(reverse("propietarios:lista") + "?page=2")
        self.assertEqual(len(r2.context["registros"]), 3)
        r3 = self.client.get(reverse("propietarios:lista") + "?q=zoe")
        self.assertEqual([p.nombre for p in r3.context["registros"]], ["Zoe Buscada"])

    def test_contrato_contar_y_opciones(self):
        crear_propietario(nombre="B")
        crear_propietario(nombre="A")
        self.assertEqual(servicios.contar(), 2)
        self.assertEqual([p.nombre for p in servicios.opciones()], ["A", "B"])
