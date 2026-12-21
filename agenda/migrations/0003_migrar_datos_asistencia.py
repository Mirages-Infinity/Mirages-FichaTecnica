from django.db import migrations


def migrar_datos(apps, schema_editor):
    Cita = apps.get_model("agenda", "Cita")
    AsistenciaCita = apps.get_model("agenda", "AsistenciaCita")
    try:
        RecordatorioWhatsApp = apps.get_model("notificaciones", "RecordatorioWhatsApp")
    except LookupError:
        RecordatorioWhatsApp = None

    for cita in Cita.objects.all():
        if cita.paciente_id is None:
            continue
        AsistenciaCita.objects.get_or_create(
            cita_id=cita.id,
            paciente_id=cita.paciente_id,
            defaults={
                "estado_asistencia": cita.estado_asistencia,
                "confirmado_por_cuidador": cita.confirmado_por_cuidador,
                "fecha_confirmacion": cita.fecha_confirmacion,
            },
        )
        if RecordatorioWhatsApp is not None:
            RecordatorioWhatsApp.objects.filter(cita_id=cita.id, paciente_id__isnull=True).update(
                paciente_id=cita.paciente_id
            )


def revertir(apps, schema_editor):
    AsistenciaCita = apps.get_model("agenda", "AsistenciaCita")
    AsistenciaCita.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("agenda", "0002_asistenciacita_pacientes_m2m"),
        ("notificaciones", "0002_recordatoriowhatsapp_paciente"),
    ]

    operations = [
        migrations.RunPython(migrar_datos, revertir),
    ]
