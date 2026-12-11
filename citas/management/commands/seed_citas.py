from datetime import time, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from citas.models import Cita
from mascotas.models import Mascota
from propietarios.models import Propietario
from veterinarios import servicios as veterinarios_servicios
from veterinarios.models import Veterinario


class Command(BaseCommand):
    help = (
        "Crea datos de demostración conectados entre módulos: veterinarios "
        "iniciales, 12 propietarios, 12 mascotas y 12 citas (prueba de paginación)."
    )

    def handle(self, *args, **options):
        veterinarios_servicios.cargar_iniciales()
        veterinarios = list(Veterinario.objects.filter(activo=True).order_by("id"))
        especies = [e for e, _ in Mascota.Especie.choices]
        estados = [
            Cita.Estado.PENDIENTE,
            Cita.Estado.CONFIRMADA,
            Cita.Estado.ATENDIDA,
            Cita.Estado.CANCELADA,
        ]
        hoy = timezone.localdate()
        creadas = 0
        for i in range(1, 13):
            # Reutiliza el propietario si ya existe (p. ej. creado por la migración 0002).
            propietario = Propietario.objects.filter(
                nombre=f"Propietario demo {i}"
            ).first() or Propietario.objects.create(
                nombre=f"Propietario demo {i}",
                documento=f"{1000000 + i}",
                telefono=f"300000{i:04d}",
                correo=f"propietario{i}@demo.com",
            )
            mascota, _ = Mascota.objects.get_or_create(
                propietario=propietario,
                nombre=f"Mascota demo {i}",
                defaults={
                    "especie": especies[i % len(especies)],
                    "raza": "Mestizo",
                    "edad": f"{i} años",
                },
            )
            _, nueva = Cita.objects.get_or_create(
                mascota=mascota,
                fecha=hoy + timedelta(days=i),
                hora=time(8 + (i % 8), 0),
                defaults={
                    "veterinario": veterinarios[i % len(veterinarios)] if veterinarios else None,
                    "motivo": f"Servicio demo {i}",
                    "estado": estados[i % len(estados)],
                },
            )
            creadas += int(nueva)
        self.stdout.write(self.style.SUCCESS(
            f"Listo. Citas nuevas: {creadas}. Total citas: {Cita.objects.count()}."
        ))
