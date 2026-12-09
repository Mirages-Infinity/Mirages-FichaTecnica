# Plataforma Centro TEA — Ficha Técnica

Plataforma web (Django + Tailwind CSS) para el Programa de Atención Integral del Autismo: ficha técnica por paciente, agenda por profesional con colores por especialidad, control de asistencia, ficha de evolución con adjuntos, reportes mensuales y recordatorios de WhatsApp (preparados para activar).

## Requisitos

- Python 3.12+ (ya incluido en este equipo)
- Node.js (solo necesario si se quiere recompilar el CSS de Tailwind)

## Primeros pasos (ya hechos en este equipo)

El proyecto ya quedó instalado y con datos de ejemplo. Para volver a levantarlo:

```powershell
cd "Mis Proyectos\Mirages-FichaTecnica"
venv\Scripts\python manage.py runserver
```

Luego abrir `http://127.0.0.1:8000/` en el navegador.

### Inicio de sesión

El usuario para ingresar a la plataforma es el **RUT** de cada persona (admin o médico), no un nombre de usuario. El campo lo formatea automáticamente mientras se escribe (puntos y guión).

### Usuario administrador

- RUT: `19.845.347-1`
- Contraseña: `admin123`

**Importante:** esta contraseña es la inicial. Cualquier usuario (admin o médico) puede cambiar su propia contraseña en cualquier momento desde "Cambiar contraseña" en el menú lateral.

Todo el uso diario (crear médicos, pacientes, agendar citas, etc.) se hace **dentro de la plataforma**, no en `/admin/`. El panel `/admin/` de Django queda solo como respaldo técnico para un desarrollador.

## Datos de ejemplo cargados

Para que puedan explorar la plataforma ya hay cargado:
- 4 especialidades (Terapia Ocupacional, Fonoaudiología, Educación Diferencial, Psicología)
- 2 profesionales de prueba (RUT `22.222.222-2` y `33.333.333-3`, contraseña `Temporal123*`)
- 1 paciente de prueba con una ficha de evolución y un archivo adjunto
- 1 diagnóstico de catálogo

Pueden borrar estos datos de prueba desde la misma plataforma (dar de baja paciente, desactivar profesionales) cuando empiecen a cargar datos reales.

## Recompilar el CSS (Tailwind)

Los estilos ya están compilados en `static/css/output.css`. Si editan clases de Tailwind en las plantillas y necesitan recompilar:

```powershell
npm install
npm run build:css
```

## Recordatorios de WhatsApp

Por ahora el envío de WhatsApp queda **en modo simulado**: el sistema arma el mensaje y lo deja registrado (no se envía realmente), porque enviar WhatsApp real requiere contratar un proveedor oficial (Twilio o la API de WhatsApp Business de Meta).

Cuando contraten uno, hay que completar sus credenciales en el archivo `.env` (ver `.env.example`) y cambiar `WHATSAPP_BACKEND` a:
- `notificaciones.backends.TwilioWhatsAppBackend`, o
- `notificaciones.backends.MetaCloudWhatsAppBackend`

El comando que revisa las citas del día siguiente y genera los recordatorios es:

```powershell
venv\Scripts\python manage.py enviar_recordatorios
```

Para que se ejecute solo todos los días, se puede programar con el "Programador de tareas" de Windows (por ejemplo, cada hora).

## Estructura del proyecto

- `accounts/` — usuarios (administrador / médico), especialidades, login
- `pacientes/` — ficha técnica de pacientes y catálogo de diagnósticos
- `agenda/` — citas, calendario, asistencia, reportes mensuales
- `evoluciones/` — ficha de evolución y archivos adjuntos
- `notificaciones/` — recordatorios de WhatsApp
- `core/` — panel principal y datos iniciales (`seed_inicial`)
- `templates/` — todas las vistas HTML con Tailwind
- `static/` — logo e íconos del centro, CSS compilado
