import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('agenda', '0001_initial'),
        ('pacientes', '0002_paciente_grado_tdah_paciente_rut_cuidador'),
    ]

    operations = [
        migrations.AlterField(
            model_name='cita',
            name='paciente',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='citas_legacy', to='pacientes.paciente'),
        ),
        migrations.CreateModel(
            name='AsistenciaCita',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('estado_asistencia', models.CharField(choices=[('PENDIENTE', 'Pendiente'), ('ASISTIO', 'Asistió'), ('NO_ASISTIO', 'No asistió'), ('REPROGRAMADA', 'Reprogramada / Justificada')], default='PENDIENTE', max_length=20)),
                ('confirmado_por_cuidador', models.BooleanField(default=False)),
                ('fecha_confirmacion', models.DateTimeField(blank=True, null=True)),
                ('cita', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='asistencias', to='agenda.cita')),
                ('paciente', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='asistencias_citas', to='pacientes.paciente')),
            ],
            options={
                'verbose_name': 'Asistencia',
                'verbose_name_plural': 'Asistencias',
                'unique_together': {('cita', 'paciente')},
            },
        ),
        migrations.AddField(
            model_name='cita',
            name='pacientes',
            field=models.ManyToManyField(help_text='Uno o varios niños (sesión individual o grupal).', related_name='citas', through='agenda.AsistenciaCita', to='pacientes.paciente'),
        ),
    ]
