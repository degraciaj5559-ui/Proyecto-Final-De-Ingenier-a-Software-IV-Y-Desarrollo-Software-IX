# Parte adicional del proyecto — Portal por rol, marca e íconos

Este documento resume la parte adicional pedida para el proyecto final:
páginas principales por rol (tipo campus virtual / Moodle), perfiles con
foto, íconos por asignatura, nombre y refrán del proyecto, y la conexión
entre todas las páginas — manteniendo la base de datos en 3FN.

## 1. Nombre y refrán del proyecto

- **Nombre:** NexoAcadémico
- **Refrán:** *"Tu universidad, conectada en un solo lugar."*
- Definidos en `lms_universitario/settings.py` (`PROJECT_NAME`,
  `PROJECT_SLOGAN`) e inyectados a **todos** los templates mediante el
  context processor `usuarios.context_processors.marca_institucional`.
  Aparecen en el sidebar, el dashboard, el portal y la página pública.

## 2. Portal principal por rol (`/portal/`)

Nueva capa de páginas (`usuarios/views_portal.py`, `usuarios/urls_portal.py`,
`templates/portal/`) que **complementa** —no reemplaza— el dashboard
administrativo ya existente en `/dashboard/`. `/portal/` redirige
automáticamente según el rol (`portal_home`).

### `/portal/estudiante/`
- Lista de "Mis Cursos" (matriculados) y "Lista de Cursos" disponibles.
- Filtro de búsqueda por **profesor, asignatura, turno, facultad, carrera
  y año**.
- Matrícula directa desde la tarjeta del curso.
- Cada curso muestra un **ícono especializado** según la asignatura.
- Botón para ir al Dashboard completo y al Perfil.

### `/portal/docente/`
- Lista de cursos que imparte.
- Filtro de búsqueda de **estudiantes** por año, nombre, turno, facultad
  y carrera, con matrícula directa del estudiante encontrado en uno de
  sus propios cursos (`portal_docente_matricular`).

### `/portal/administrador/`
- Estadísticas globales (estudiantes, docentes, cursos, facultades,
  carreras) y accesos rápidos a las páginas de gestión ya existentes.
- **Subdivisión de docentes** por materia, año, turno, carrera, facultad
  y experiencia, con un filtro de búsqueda completo sobre esos mismos
  criterios.

## 3. Perfiles por rol (con foto o inicial por defecto)

`templates/usuarios/perfil_estudiante.html`,
`perfil_docente.html` y `perfil_administrador.html` (servidos por la
misma vista `usuarios.views.perfil`, que ahora elige la plantilla según
el rol). Cada uno reutiliza el mismo formulario de edición
(`_perfil_form.html`) y el mismo avatar (`_perfil_avatar.html`): si el
usuario no tiene `foto_perfil`, se muestra un círculo con sus iniciales
(o un ícono genérico si aún no tiene nombre).

## 4. Íconos especializados por asignatura

`academico/icons.py` + el template tag `academico_extras` (`{% icono_curso %}`,
`{% color_curso %}`) calculan un ícono de Font Awesome y un color según
palabras clave en el nombre de la asignatura/curso (programación, bases
de datos, matemática, redes, contabilidad, salud, etc.). **No se agregó
ninguna columna a la base de datos** para esto: el ícono se calcula en
tiempo real, así que no introduce ninguna dependencia derivada que
pudiera romper la 3FN.

## 5. Conexión entre todas las páginas

- El sidebar (`templates/base/base.html`) ahora tiene un enlace fijo
  **"Mi Portal"** además de "Dashboard" y "Mi Perfil".
- El Dashboard tiene un botón **"Ir a mi Portal"**.
- Cada página de Perfil tiene botones **"Ir a mi Portal"** e
  **"Ir al Dashboard"**.
- El portal de cada rol enlaza de vuelta al Dashboard y al Perfil.

## 6. Cambios en la base de datos (se mantiene la 3FN)

Se agregaron dos **atributos atómicos** al modelo `Usuario` (no derivados,
no dependientes de otro atributo no clave — mismo criterio ya aplicado en
`NORMALIZACION_3FN.md` para `docente_nombre_manual`/`horario`):

- `anios_experiencia` (entero, opcional)
- `especialidad` (texto corto, opcional)

Ambos solo aplican a docentes (regla de negocio, no de datos) y se usan
para la subdivisión/búsqueda de docentes en el portal del administrador.
Migración: `usuarios/migrations/0003_usuario_experiencia_docente.py`.
No se creó ninguna tabla nueva ni se tocó ninguna tabla existente más
allá de este `AddField`.

## 7. Archivos nuevos / modificados (resumen)

**Nuevos:**
- `usuarios/views_portal.py`, `usuarios/urls_portal.py`
- `usuarios/context_processors.py`
- `academico/icons.py`, `academico/templatetags/academico_extras.py`
- `usuarios/migrations/0003_usuario_experiencia_docente.py`
- `templates/portal/portal_estudiante.html`
- `templates/portal/portal_docente.html`
- `templates/portal/portal_administrador.html`
- `templates/usuarios/perfil_estudiante.html`
- `templates/usuarios/perfil_docente.html`
- `templates/usuarios/perfil_administrador.html`
- `templates/usuarios/_perfil_form.html`, `_perfil_avatar.html`

**Modificados:**
- `usuarios/models.py`, `usuarios/forms.py`, `usuarios/views.py`, `usuarios/admin.py`
- `evaluaciones/views.py` (filtro `?curso=` en lista de evaluaciones)
- `lms_universitario/settings.py`, `lms_universitario/urls.py`
- `templates/base/base.html`, `templates/base/dashboard.html`
- `templates/home/index.html` (nombre/refrán del proyecto)
- `templates/cursos/detalle_curso.html` (enlace a tareas del curso)
- `static/css/lms.css` (clases `.portal-*`, `.course-icon-badge`, y se
  completaron `stat-purple`/`stat-teal`/`stat-rose` que faltaban,
  reutilizando siempre la misma paleta de colores ya definida en
  `:root`, para no romper el diseño existente).
