from django.core.management.base import BaseCommand

from veterinarios import servicios


class Command(BaseCommand):
    help = "Carga los veterinarios iniciales de Odd Atelier Vet (si no existen)."

    def handle(self, *args, **options):
        creados = servicios.cargar_iniciales()
        self.stdout.write(self.style.SUCCESS(
            f"Veterinarios creados: {creados}. Total: {servicios.contar()}."
        ))
