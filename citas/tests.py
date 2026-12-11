from datetime import date, time, timedelta

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from atelier.datos_prueba import (
    crear_cita,
    crear_mascota,
    crear_propietario,
    crear_veterinario,
    manana,
)

from . import servicios
from .models import Cita


class CitaCRUDTests(TestCase):
    """Las 6 pruebas originales del CRUD, adaptadas a las relaciones nuevas."""

    def setUp(self):
        self.client = Client()
        self.ana = crear_propietario(nombre="Ana Pérez")
        self.luna = crear_mascota(nombre="Luna", propietario=self.ana)
        self.vet = crear_veterinario(nombre="Laura Martínez")
        self.cita = crear_cita(mascota=self.luna, veterinario=self.vet)

    def payload(self, **extra):
        datos = {
            "mascota": self.luna.pk,
            "veterinario": self.vet.pk,
            "fecha": (manana() + timedelta(days=1)).isoformat(),
            "hora": "11:00",
            "motivo": "Vacunación",
            "estado": Cita.Estado.CONFIRMADA,
        }
        datos.update(extra)
        return datos

    def test_listar_citas(self):
        response = self.client.get(reverse("citas:lista"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Luna")
        self.assertContains(response, "Ana Pérez")
        self.assertContains(response, "Laura Martínez")

    def test_crear_cita_valida(self):
        max_ = crear_mascota(nombre="Max")
        response = self.client.post(reverse("citas:crear"), self.payload(mascota=max_.pk))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Cita.objects.filter(mascota__nombre="Max").exists())

    def test_crear_cita_invalida_no_guarda(self):
        before = Cita.objects.count()
        response = self.client.post(reverse("citas:crear"), {})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Cita.objects.count(), before)
        self.assertContains(response, "obligatori", status_code=400)

    def test_editar_cita(self):
        response = self.client.post(
            reverse("citas:editar", args=[self.cita.pk]),
            self.payload(fecha=self.cita.fecha.isoformat(), hora="12:15", motivo="Control"),
        )
        self.assertEqual(response.status_code, 302)
        self.cita.refresh_from_db()
        self.assertEqual(self.cita.motivo, "Control")
        self.assertEqual(self.cita.estado, Cita.Estado.CONFIRMADA)

    def test_eliminar_requiere_post(self):
        response = self.client.get(reverse("citas:eliminar", args=[self.cita.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Cita.objects.filter(pk=self.cita.pk).exists())
        response = self.client.post(reverse("citas:eliminar", args=[self.cita.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Cita.objects.filter(pk=self.cita.pk).exists())

    def test_paginacion_10_por_pagina(self):
        Cita.objects.all().delete()
        for i in range(12):
            crear_cita(fecha=manana() + timedelta(days=i), hora=time(9, 0))
        page1 = self.client.get(reverse("citas:lista"))
        self.assertEqual(len(page1.context["citas"]), 10)
        page2 = self.client.get(reverse("citas:lista") + "?page=2")
        self.assertEqual(len(page2.context["citas"]), 2)


class CitaReglasNegocioTests(TestCase):
    """Reglas de negocio de la agenda (RN-02, RN-03, RN-04, RN-05, RN-12)."""

    def setUp(self):
        self.mascota = crear_mascota(nombre="Luna")
        self.vet = crear_veterinario(nombre="Laura Martínez")
        self.fecha = manana()

    def post_crear(self, **extra):
        datos = {
            "mascota": self.mascota.pk,
            "veterinario": self.vet.pk,
            "fecha": self.fecha.isoformat(),
            "hora": "10:00",
            "motivo": "Consulta",
            "estado": Cita.Estado.PENDIENTE,
        }
        datos.update(extra)
        return self.client.post(reverse("citas:crear"), datos)

    def test_rn02_no_agenda_en_fecha_pasada(self):
        ayer = timezone.localdate() - timedelta(days=1)
        r = self.post_crear(fecha=ayer.isoformat())
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "ya pasó", status_code=400)

    def test_rn03_veterinario_no_tiene_dos_citas_a_la_misma_hora(self):
        crear_cita(veterinario=self.vet, fecha=self.fecha, hora=time(10, 0))
        r = self.post_crear()
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "ya tiene una cita activa", status_code=400)

    def test_rn03_cita_cancelada_libera_el_horario(self):
        crear_cita(veterinario=self.vet, fecha=self.fecha, hora=time(10, 0),
                   estado=Cita.Estado.CANCELADA)
        r = self.post_crear()
        self.assertEqual(r.status_code, 302)

    def test_rn04_mascota_no_tiene_dos_citas_a_la_misma_hora(self):
        crear_cita(mascota=self.mascota, fecha=self.fecha, hora=time(10, 0))
        r = self.post_crear()  # otro veterinario distinto, misma mascota
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "Luna ya tiene una cita activa", status_code=400)

    def test_rn05_veterinario_inactivo_no_recibe_citas(self):
        self.vet.activo = False
        self.vet.save()
        r = self.post_crear()
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Cita.objects.count(), 0)

    def test_rn12_cita_nueva_no_nace_atendida(self):
        r = self.post_crear(estado=Cita.Estado.ATENDIDA)
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "solo puede registrarse como Pendiente o Confirmada", status_code=400)

    def test_editar_cita_pasada_atendida_no_falla(self):
        """Una cita antigua puede actualizarse (p. ej. el motivo) sin romper RN-02."""
        pasada = crear_cita(mascota=self.mascota, veterinario=self.vet,
                            fecha=date(2026, 1, 15), hora=time(9, 0),
                            estado=Cita.Estado.ATENDIDA)
        r = self.client.post(reverse("citas:editar", args=[pasada.pk]), {
            "mascota": self.mascota.pk, "veterinario": self.vet.pk,
            "fecha": "2026-01-15", "hora": "09:00",
            "motivo": "Vacunación anual", "estado": Cita.Estado.ATENDIDA,
        })
        self.assertEqual(r.status_code, 302)
        pasada.refresh_from_db()
        self.assertEqual(pasada.motivo, "Vacunación anual")

    def test_editar_conserva_veterinario_que_quedo_inactivo(self):
        cita = crear_cita(mascota=self.mascota, veterinario=self.vet)
        self.vet.activo = False
        self.vet.save()
        r = self.client.post(reverse("citas:editar", args=[cita.pk]), {
            "mascota": self.mascota.pk, "veterinario": self.vet.pk,
            "fecha": cita.fecha.isoformat(), "hora": "10:30",
            "motivo": "Control", "estado": Cita.Estado.CONFIRMADA,
        })
        self.assertEqual(r.status_code, 302)

    def test_servicio_validar_reglas_sin_errores(self):
        errores = servicios.validar_reglas_agenda(
            mascota=self.mascota, veterinario=self.vet, fecha=self.fecha,
            hora=time(15, 0), estado=Cita.Estado.PENDIENTE,
        )
        self.assertEqual(errores, {})

    def test_propietario_se_obtiene_de_la_mascota(self):
        cita = crear_cita(mascota=self.mascota)
        self.assertEqual(cita.propietario, self.mascota.propietario)
