# Normalización a 3FN — LMS Universitario (MariaDB)

## 1. Método de análisis

Se revisaron los 12 modelos del proyecto (Django ORM → tablas MariaDB) verificando, tabla por tabla:

1. **1FN**: valores atómicos, sin grupos repetitivos.
2. **2FN**: sin dependencias parciales (solo aplica a claves compuestas; aquí todas las tablas usan clave primaria surrogate `id`, así que 2FN se cumple automáticamente en todos los casos).
3. **3FN**: ningún atributo no clave depende de otro atributo no clave (dependencia transitiva).

## 2. Diagnóstico

La base de datos ya estaba, en su mayoría, correctamente normalizada: cada FK es el propio determinante de la relación (no un atributo derivado duplicado), y no existen columnas que puedan calcularse a partir de otras columnas no clave de la misma tabla.

Se identificó **un solo patrón real de violación de 3FN**, repetido en 5 tablas: campos `CharField` con `choices` fijos **en el código Python** (`rol`, `tipo` de evaluación, `tipo` de notificación, `turno`, `día`). Esto no es una dependencia transitiva clásica entre dos atributos de la misma fila, pero sí es una **dependencia funcional no representada como relación de datos**: el conjunto de valores válidos y su etiqueta (`'docente' → 'Docente'`) vive fuera de la base de datos, en código, lo que:

- Impide agregar/editar valores sin desplegar código nuevo (no escalable).
- No permite integridad referencial declarativa (nada evita que un valor "raro" llegue a la columna si se salta el ORM, p. ej. desde una migración de datos externa o `raw SQL`).
- Duplica la relación código→etiqueta en cada lugar del código que necesita mostrarla.

### Campos revisados y **no** modificados (no son violaciones reales)

- `Curso.nombre`, `Curso.descripcion`, `Curso.creditos`: aunque existe `Curso.asignatura` (FK), estos campos **no dependen funcionalmente de forma total** de `asignatura`, porque `asignatura` es opcional (`null=True`) — el formulario (`CursoForm`) permite crear cursos independientes de la malla curricular. No hay una dependencia funcional válida sobre el 100% de las filas, así que no se tocan (evita romper la función de "curso libre").
- `Curso.docente_nombre_manual` y `Curso.horario` (texto libre): mismo caso — son alternativas explícitas para cuando no hay `docente` (FK a `Usuario`) o no hay `HorarioDia` estructurado. Es una regla de negocio documentada en el propio código (`help_text`), no una redundancia de datos.

## 3. Cambios aplicados

Se crearon **5 tablas catálogo nuevas** (todas las tablas originales se conservan intactas) y se reemplazaron los `CharField(choices=...)` correspondientes por `ForeignKey`:

| Tabla nueva | App | Reemplaza a |
|---|---|---|
| `Rol` | usuarios | `Usuario.rol` |
| `Turno` | academico | `Grupo.turno` |
| `DiaSemana` | academico | `HorarioDia.dia` |
| `TipoEvaluacion` | evaluaciones | `Evaluacion.tipo` |
| `TipoNotificacion` | notificaciones | `Notificacion.tipo` |

**Decisión clave de diseño**: la clave primaria de cada catálogo es el propio código (`codigo = CharField(primary_key=True)`, ej. `'docente'`, `'matutino'`, `'lunes'`). Esto significa que el valor almacenado en la columna FK (`rol_id`, `turno_id`, etc.) es **exactamente el mismo string** que se guardaba antes en el `CharField`. Gracias a esto:

- Todos los filtros existentes (`Usuario.objects.filter(rol='docente')`, `limit_choices_to={'rol': 'docente'}`, etc.) siguen funcionando sin cambios.
- Los formularios que envían el valor como texto plano (radios HTML escritos a mano en `registro.html`, `crear_usuario_admin.html`) siguen funcionando sin cambios.
- Solo fue necesario ajustar los puntos donde el código comparaba el atributo directamente contra un string en memoria (`self.rol == 'estudiante'`) o lo usaba como clave de diccionario — porque ahí sí cambia de "string" a "objeto relacionado". Se corrigieron usando `_id` (`self.rol_id == 'estudiante'`), que sigue siendo el string sin disparar una consulta extra, preservando el comportamiento exacto.
- Se agregaron métodos `get_rol_display()`, `get_turno_display()`, `get_dia_display()`, `get_tipo_display()` manuales, porque Django solo genera ese método automáticamente para `choices`; con FK hay que definirlo (ya se hizo, devuelven `self.<campo>.nombre`).

### Archivos modificados

- `usuarios/models.py`, `academico/models.py`, `evaluaciones/models.py`, `notificaciones/models.py` — nuevos modelos catálogo + FKs.
- `usuarios/admin.py`, `academico/admin.py`, `evaluaciones/admin.py`, `notificaciones/admin.py` — registro de los catálogos (editables desde `/admin/`).
- `academico/views.py` — `mi_horario()` indexaba un diccionario por `h.dia`; se corrigió a `h.dia_id`.
- `evaluaciones/views.py`, `cursos/views.py` — creación de `Notificacion(tipo='info'/'success')` → `tipo_id=...`.
- `templates/usuarios/lista_usuarios.html`, `templates/notificaciones/lista.html`, `templates/evaluaciones/mis_calificaciones.html`, `templates/evaluaciones/lista_evaluaciones.html`, `templates/evaluaciones/registrar_calificaciones.html` — comparaciones `u.rol == 'x'` / `algo.tipo == 'x'` → `..._id == 'x'`.
- `scripts/cargar_datos_prueba.py` — mismos ajustes (`rol_id=`, `tipo_id=`, `turno_id=`, `dia_id=`) para que el script de datos de prueba siga funcionando igual.

### Migraciones nuevas

Se generaron migraciones de esquema (`0001_initial`/`0002_initial` en cada app afectada) y **migraciones de datos** que siembran automáticamente los catálogos al correr `migrate` (no se pierde ningún valor existente, los códigos son idénticos a los `choices` anteriores):

- `usuarios/migrations/0002_seed_roles.py`
- `academico/migrations/0003_seed_catalogos.py` (Turno + DiaSemana)
- `evaluaciones/migrations/0003_seed_tipos.py`
- `notificaciones/migrations/0003_seed_tipos.py`

## 4. Validación realizada

Se instaló Django temporalmente en un entorno de prueba (SQLite, solo para generar/validar migraciones sin depender de un servidor MariaDB) y se verificó de punta a punta:

- `python manage.py makemigrations` sin advertencias ni conflictos.
- `python manage.py migrate` — todas las migraciones (esquema + siembra de catálogos) aplican limpiamente.
- `python manage.py shell < scripts/cargar_datos_prueba.py` — carga completa sin errores.
- Pruebas HTTP con `django.test.Client` autenticado como administrador, docente y estudiante: dashboard, listado de usuarios, cursos, horario, notificaciones, académico (grupos/carreras/asignaturas), evaluaciones — todas responden `200`.
- Flujos de escritura completos probados vía POST real: crear usuario con rol (admin y registro público), crear curso, matricularse (dispara notificación con FK `tipo`), crear evaluación (FK `tipo`), registrar calificaciones en bloque (dispara notificación).
- `python manage.py check` — sin errores.
- Admin de Django: los 5 catálogos nuevos son gestionables (alta/edición) desde `/admin/`, cumpliendo el objetivo de "escalable" (agregar un nuevo rol, tipo de evaluación, turno, etc. ya no requiere tocar código, solo agregar una fila).

Antes de entregar el proyecto se restauró `settings.py` a su configuración original de MariaDB (el cambio a SQLite fue solo temporal, para esta validación).

## 5. Cómo desplegar

Igual que antes — no cambia el procedimiento:

```bash
mariadb -u root -p < scripts/crear_bd.sql
bash setup.sh
```

`setup.sh` corre `makemigrations` + `migrate`, lo cual generará las tablas nuevas (`Rol`, `Turno`, `DiaSemana`, `TipoEvaluacion`, `TipoNotificacion`) y las poblará automáticamente con los mismos valores que antes existían como `choices`. Si ya tenías una base de datos MariaDB con la versión anterior del esquema, se recomienda partir de una base limpia (`DROP DATABASE` + `crear_bd.sql`) ya que este proyecto aún no tenía migraciones aplicadas en producción.
