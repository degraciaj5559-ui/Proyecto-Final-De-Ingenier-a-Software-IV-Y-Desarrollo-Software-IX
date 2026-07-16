# LMS Universitario — Versión MariaDB

Sistema de Gestión de Aprendizaje Universitario  
**José De Gracia | Desarrollo IX | UTP 2026**

---

## Requisitos previos

- Python 3.10+
- **MariaDB 10.6+** instalado y corriendo
- `libmariadb-dev` (Linux) o MariaDB Connector/C (Windows/Mac)

## Configuración rápida

### 1. Crear la base de datos en MariaDB

```bash
mariadb -u root -p < scripts/crear_bd.sql
```

Esto crea:
- Base de datos: `plataforma_educativa` (utf8mb4)
- Usuario: `lms_user` / contraseña: `lms_password_2026`

### 2. Ejecutar el setup

```bash
bash setup.sh
```

### 3. Correr el servidor

```bash
source venv/bin/activate
python manage.py runserver
```

Accede en: http://127.0.0.1:8000

---

## Conexión a la base de datos (settings.py)

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'plataforma_educativa',
        'USER': 'lms_user',
        'PASSWORD': 'lms_password_2026',
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}
```

Cambia `USER`, `PASSWORD`, `HOST` o `PORT` según tu entorno.

---

## Dependencias Python

| Paquete | Versión |
|---|---|
| Django | 4.2.13 |
| mysqlclient | 2.2.4 |
| Pillow | 10.3.0 |
| django-crispy-forms | 2.1 |
| crispy-bootstrap5 | 0.7 |

---

## Apps incluidas

- `usuarios` — Autenticación y perfiles (Admin, Docente, Estudiante)
- `cursos` — Gestión de cursos
- `evaluaciones` — Evaluaciones y calificaciones
- `academico` — Años académicos, carreras, asignaturas, grupos, horarios
- `facultades` — Facultades y estructura académica
- `matricula_utp` — Citas de matrícula, horario armable, becas, pagos
- `reportes` — Reportes por rol
- `notificaciones` — Sistema de notificaciones
- `aula_virtual` — **Aula virtual tipo Moodle**: contenido del curso por
  temas/recursos, tareas con entrega de archivos, foros de discusión,
  cuestionarios en línea autocalificados, calendario, mensajería interna
  y control de asistencia. Ver `AULA_VIRTUAL.md` para el detalle completo.

## Portal principal por rol (`/portal/`)

Además del Dashboard administrativo original (`/dashboard/`), el sistema
incluye páginas principales tipo "campus virtual" para cada rol, con
filtros de búsqueda, listado/matrícula de cursos y perfiles con foto:

- `/portal/estudiante/` — cursos disponibles, filtro por profesor,
  asignatura, turno, facultad, carrera y año; matrícula directa.
- `/portal/docente/` — mis cursos + búsqueda y matrícula de estudiantes
  por año, nombre, turno, facultad y carrera.
- `/portal/administrador/` — estadísticas globales y búsqueda completa de
  docentes (subdivisión por materia, año, turno, carrera, facultad y
  experiencia).

Ver `NUEVAS_FUNCIONALIDADES.md` para el detalle completo de esta parte
adicional del proyecto.
