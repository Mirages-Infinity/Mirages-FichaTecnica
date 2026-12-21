from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('agenda', '0003_migrar_datos_asistencia'),
    ]

    operations = [
        migrations.RemoveField(model_name='cita', name='confirmado_por_cuidador'),
        migrations.RemoveField(model_name='cita', name='estado_asistencia'),
        migrations.RemoveField(model_name='cita', name='fecha_confirmacion'),
        migrations.RemoveField(model_name='cita', name='paciente'),
    ]
