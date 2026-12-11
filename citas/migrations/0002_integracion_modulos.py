"""
Integración de Citas con Mascotas, Propietarios y Veterinarios.

Paso 1 (esquema): agrega las relaciones nuevas como opcionales.
Paso 2 (datos):   convierte cada cita antigua (propietario y mascota en texto)
                  en registros reales de Propietario y Mascota, SIN perder citas.
Paso 3 (esquema): elimina los campos de texto y deja 'mascota' como relación.

Los propietarios creados aquí reciben un documento provisional "MIG-0001",
"MIG-0002", ... para identificarlos y completarlos después desde el módulo
Propietarios. Las mascotas creadas quedan con especie "Otro" y raza/edad
"Sin dato" porque esa información no existía en la cita original.
"""

import django.db.models.deletion
from django.db import migrations, models


def convertir_texto_a_relaciones(apps, schema_editor):
    Cita = apps.get_model("citas", "Cita")
    Propietario = apps.get_model("propietarios", "Propietario")
    Mascota = apps.get_model("mascotas", "Mascota")

    propietarios_por_nombre = {}
    consecutivo = Propietario.objects.filter(documento__startswith="MIG-").count()

    for cita in Cita.objects.order_by("id"):
        nombre_prop = " ".join((cita.propietario or "Sin nombre").split())
        nombre_masc = " ".join((cita.mascota or "Sin nombre").split())

        clave = nombre_prop.lower()
        propietario = propietarios_por_nombre.get(clave)
        if propietario is None:
            propietario = Propietario.objects.filter(nombre__iexact=nombre_prop).first()
            if propietario is None:
                consecutivo += 1
                propietario = Propietario.objects.create(
                    nombre=nombre_prop,
                    documento=f"MIG-{consecutivo:04d}",
                    telefono="",
                    correo="",
                )
            propietarios_por_nombre[clave] = propietario

        mascota = Mascota.objects.filter(
            propietario=propietario, nombre__iexact=nombre_masc
        ).first()
        if mascota is None:
            mascota = Mascota.objects.create(
                nombre=nombre_masc,
                especie="Otro",
                raza="Sin dato",
                edad="Sin dato",
                propietario=propietario,
            )

        cita.mascota_ref = mascota
        cita.save(update_fields=["mascota_ref"])


def revertir_relaciones_a_texto(apps, schema_editor):
    Cita = apps.get_model("citas", "Cita")
    for cita in Cita.objects.select_related("mascota_ref__propietario"):
        cita.mascota = cita.mascota_ref.nombre
        cita.propietario = cita.mascota_ref.propietario.nombre
        cita.save(update_fields=["mascota", "propietario"])


class Migration(migrations.Migration):

    dependencies = [
        ("citas", "0001_initial"),
        ("mascotas", "0001_initial"),
        ("propietarios", "0001_initial"),
        ("veterinarios", "0001_initial"),
    ]

    operations = [
        # ---- Paso 1 ----
        migrations.AddField(
            model_name="cita",
            name="mascota_ref",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="+",
                to="mascotas.mascota",
            ),
        ),
        migrations.AddField(
            model_name="cita",
            name="veterinario",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="citas",
                to="veterinarios.veterinario",
                verbose_name="Veterinario",
            ),
        ),
        # ---- Paso 2 ----
        migrations.RunPython(convertir_texto_a_relaciones, revertir_relaciones_a_texto),
        # ---- Paso 3 ----
        migrations.RemoveField(model_name="cita", name="propietario"),
        migrations.RemoveField(model_name="cita", name="mascota"),
        migrations.RenameField(model_name="cita", old_name="mascota_ref", new_name="mascota"),
        migrations.AlterField(
            model_name="cita",
            name="mascota",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="citas",
                to="mascotas.mascota",
                verbose_name="Mascota",
            ),
        ),
        migrations.AddIndex(
            model_name="cita",
            index=models.Index(fields=["fecha", "hora"], name="cita_fecha_hora_idx"),
        ),
    ]
