from django.test import TestCase
from django.urls import reverse

from atelier.datos_prueba import crear_cita, crear_mascota, crear_propietario

from .models import Mascota


class MascotaModuloTests(TestCase):
    """Pruebas unitarias e integración Mascotas ↔ Propietarios (RF-MAS)."""

    def setUp(self):
        self.ana = crear_propietario(nombre="Ana Pérez")

    def datos(self, **extra):
        d = {"nombre": "Luna", "especie": "Gato", "raza": "Angora",
             "edad": "3 años", "propietario": self.ana.pk}
        d.update(extra)
        return d

    def test_crear_mascota_vinculada_a_propietario(self):
        r = self.client.post(reverse("mascotas:crear"), self.datos())
        self.assertRedirects(r, reverse("mascotas:lista"))
        m = Mascota.objects.get()
        self.assertEqual(m.propietario, self.ana)
        self.assertEqual(self.ana.mascotas.count(), 1)

    def test_propietario_inexistente_rechazado(self):
        r = self.client.post(reverse("mascotas:crear"), self.datos(propietario=9999))
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Mascota.objects.count(), 0)

    def test_especie_fuera_de_lista_rechazada(self):
        r = self.client.post(reverse("mascotas:crear"), self.datos(especie="Dragón"))
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Mascota.objects.count(), 0)

    def test_nombre_repetido_mismo_propietario_rechazado(self):
        crear_mascota(nombre="Luna", propietario=self.ana)
        r = self.client.post(reverse("mascotas:crear"), self.datos())
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "ya tiene una mascota registrada con ese nombre", status_code=400)

    def test_mismo_nombre_otro_propietario_permitido(self):
        crear_mascota(nombre="Luna", propietario=crear_propietario())
        r = self.client.post(reverse("mascotas:crear"), self.datos())
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Mascota.objects.filter(nombre="Luna").count(), 2)

    def test_editar_mascota(self):
        m = crear_mascota(propietario=self.ana)
        r = self.client.post(reverse("mascotas:editar", args=[m.pk]), self.datos(edad="4 años"))
        self.assertEqual(r.status_code, 302)
        m.refresh_from_db()
        self.assertEqual(m.edad, "4 años")

    def test_no_elimina_mascota_con_citas(self):
        cita = crear_cita()
        r = self.client.post(reverse("mascotas:eliminar", args=[cita.mascota.pk]), follow=True)
        self.assertTrue(Mascota.objects.filter(pk=cita.mascota.pk).exists())
        self.assertContains(r, "No se puede eliminar")

    def test_elimina_mascota_sin_citas(self):
        m = crear_mascota(propietario=self.ana)
        self.client.post(reverse("mascotas:eliminar", args=[m.pk]))
        self.assertFalse(Mascota.objects.filter(pk=m.pk).exists())

    def test_busqueda_por_propietario(self):
        crear_mascota(nombre="Rocky", propietario=self.ana)
        crear_mascota(nombre="Toby")
        r = self.client.get(reverse("mascotas:lista") + "?q=Ana")
        self.assertEqual([m.nombre for m in r.context["registros"]], ["Rocky"])
