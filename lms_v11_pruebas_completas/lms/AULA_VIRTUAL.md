# Aula Virtual — módulo tipo Moodle

Este documento describe la app **`aula_virtual`**, agregada para completar
el LMS con el "aula" propiamente dicha (lo que antes solo cubría matrícula,
horarios y notas por porcentaje). Es una app nueva y **no modifica ninguna
tabla existente** de `cursos`, `evaluaciones`, `usuarios`, `academico`,
`facultades`, `notificaciones` ni `matricula_utp` — solo se conecta a ellas
por llave foránea (`cursos.Curso`, `evaluaciones.Evaluacion`,
`usuarios.Usuario`).

## 1. Módulos incluidos

| Módulo | Modelos principales | Qué resuelve |
|---|---|---|
| Contenido del curso | `Tema`, `Recurso` | Secciones/semanas con archivos, enlaces o videos, como los "Temas" de Moodle. |
| Tareas | `Tarea`, `EntregaTarea` | El estudiante sube un archivo; el docente lo revisa, comenta y califica. |
| Foros | `Foro`, `Discusion`, `MensajeForo` | Foros por curso, con discusiones (hilos) fijables/cerrables. |
| Cuestionarios | `Cuestionario`, `Pregunta`, `OpcionPregunta`, `IntentoCuestionario`, `RespuestaPregunta` | Cuestionarios de opción múltiple / V-F, autocalificados al instante, con intentos limitados y ventana de disponibilidad. |
| Calendario | `EventoCalendario` | Eventos institucionales, de curso o personales; se combina en la vista con las fechas de entrega de Tareas y Cuestionarios (sin duplicarlas). |
| Mensajería | `Conversacion`, `MensajePrivado`, `UltimaLectura` | Mensajes privados 1 a 1 entre cualquier usuario del sistema. |
| Asistencia | `SesionAsistencia`, `EstadoAsistencia`, `RegistroAsistencia` | El docente toma asistencia por sesión/fecha; el estudiante ve su historial. |

## 2. Diseño en 3FN

Se siguió el mismo criterio que ya usaba el proyecto (`NORMALIZACION_3FN.md`):

- **Todo campo de "tipo/estado" fijo es un catálogo aparte**, nunca un
  `CharField` con `choices` en código: `TipoRecurso`, `EstadoEntrega`,
  `TipoPregunta`, `TipoEvento`, `EstadoAsistencia`. Cada uno tiene
  `codigo` (PK), `nombre` y `orden`, igual que `Rol`, `TipoNotificacion`,
  `EstadoMatricula`, etc. que ya existían.
- **Ningún dato derivado se guarda dos veces.** Ejemplos concretos:
  - El calendario **no** copia las fechas de entrega de `Tarea` ni de
    `Cuestionario` en una tabla de eventos; la vista `calendario()` las
    combina en tiempo de consulta con los eventos manuales
    (`EventoCalendario`).
  - La mensajería **no** guarda una fila de "leído" por cada mensaje y
    cada participante (eso sí sería redundante); guarda una sola marca
    de tiempo por usuario/conversación (`UltimaLectura`) y calcula los
    no leídos comparando fechas.
  - `Tarea.evaluacion` y `Cuestionario.evaluacion` son relaciones
    **1 a 1 opcionales** hacia `evaluaciones.Evaluacion`: si un docente
    quiere que la nota de una tarea o cuestionario cuente dentro del
    porcentaje del curso, la vincula a una Evaluación ya existente, y el
    sistema sincroniza automáticamente la fila en
    `evaluaciones.Calificacion` (ver `EntregaTarea.calificar()` e
    `IntentoCuestionario.finalizar()`) — la nota vive en un solo lugar,
    nunca se copia manualmente.
- Todas las llaves foráneas están normalizadas (nada de IDs sueltos en
  texto), y las relaciones muchos-a-muchos (participantes de una
  conversación) usan tabla intermedia estándar de Django.

## 3. Integración con lo existente

- **Acceso**: mismo criterio que `cursos`/`evaluaciones` — un estudiante
  entra al aula de un curso solo si tiene `Matricula` activa; un docente,
  solo a sus propios cursos; el administrador entra a todo.
- **Notificaciones**: usa el modelo `notificaciones.Notificacion` ya
  existente (nueva tarea, nuevo material, entrega calificada, nuevo
  mensaje, etc.), sin crear un sistema de notificaciones paralelo.
- **Navegación**: se agregó el botón "Ir al Aula Virtual" en
  `detalle_curso.html`, y una sección "Aula Virtual" en el menú lateral
  con accesos directos a Calendario y Mensajes.
- **Sin tocar `settings.py` de conexión**: la única modificación en
  `settings.py`/`urls.py` fue registrar la app `aula_virtual` y su
  `include()` de URLs; la configuración de MariaDB sigue intacta.

## 4. Migraciones

- `aula_virtual/migrations/0001_initial.py` — crea las tablas.
- `aula_virtual/migrations/0002_seed_catalogos.py` — siembra los 5
  catálogos (`TipoRecurso`, `EstadoEntrega`, `TipoPregunta`, `TipoEvento`,
  `EstadoAsistencia`), siguiendo el mismo patrón que
  `academico/migrations/0003_seed_catalogos.py`.

Para aplicar en tu base MariaDB ya existente, basta con:

```bash
python manage.py migrate
```

No requiere tocar ninguna migración anterior.

## 5. Cómo probarlo rápido

1. Inicia sesión como docente y entra a uno de tus cursos → botón
   **"Ir al Aula Virtual"**.
2. Crea un **Tema**, luego un **Recurso** dentro de ese tema.
3. Crea una **Tarea** con fecha de entrega — opcionalmente vincúlala a una
   Evaluación existente del curso.
4. Crea un **Foro**, abre una discusión.
5. Crea un **Cuestionario**, agrega preguntas de opción múltiple con sus
   opciones (marca la correcta), y publícalo.
6. Cierra sesión, entra como estudiante matriculado en ese curso: verás
   el tema/recurso, podrás entregar la tarea, participar en el foro y
   responder el cuestionario (se autocalifica al instante).
7. Desde el menú lateral, revisa **Calendario** (verá la fecha de entrega
   de la tarea automáticamente) y **Mensajes** (puede escribirle al
   docente).
8. Como docente, entra a **Asistencia** dentro del aula del curso para
   tomar lista de una fecha.

## 6. Archivos nuevos

```
aula_virtual/
├── models.py        # 24 modelos (7 módulos + 5 catálogos)
├── forms.py
├── views.py
├── urls.py
├── admin.py
└── migrations/
    ├── 0001_initial.py
    └── 0002_seed_catalogos.py
templates/aula_virtual/   # 17 plantillas
scripts/test_aula_virtual.py   # prueba de humo end-to-end de los 7 módulos
```

**Modificados:** `lms_universitario/settings.py` (app registrada),
`lms_universitario/urls.py` (`include('aula_virtual.urls')`),
`templates/base/base.html` (enlaces Calendario/Mensajes),
`templates/cursos/detalle_curso.html` (botón "Ir al Aula Virtual").

---

## 7. Fase 2 — módulos para acercarlo más a Moodle completo

Sobre la base anterior se agregaron estos módulos, siguiendo el mismo
criterio de 3FN (catálogos separados, relaciones genéricas solo donde
de verdad aplican a varias tablas, nada de datos duplicados):

| Módulo | Modelos | Notas |
|---|---|---|
| Página HTML embebida | `Recurso.contenido_html` | Nuevo tipo de recurso "Página", con un editor de texto enriquecido minimalista (negrita/cursiva/listas/enlaces vía `document.execCommand`, sin dependencias externas). |
| Paquete SCORM/H5P | `Recurso.paquete_index_path`, `ProgresoPaquete` | **Soporte simplificado, no la especificación completa**: se sube un `.zip`, el servidor lo descomprime y sirve su `index.html` en un iframe. El progreso/puntuación se captura con un puente `postMessage` propio (`ProgresoPaquete`), no con el runtime SCORM 1.2/2004 ni xAPI de H5P. Funciona bien con exportaciones H5P "standalone" que ya traen su propio JS. |
| Glosario | `TerminoGlosario` | Por curso, con buscador. |
| Rúbricas | `Rubrica`, `CriterioRubrica`, `CalificacionCriterio` | Reutilizables entre Tareas y Talleres. La nota final se calcula como % de puntos obtenidos sobre el total de la rúbrica y reutiliza `EntregaTarea.calificar()` (no duplica la sincronización con `evaluaciones.Calificacion`). |
| Talleres (evaluación por pares) | `Taller`, `EntregaTaller`, `AsignacionRevision`, `RevisionPar`, `CalificacionCriterioTaller` | Versión simplificada del "Workshop" de Moodle: el docente asigna revisiones cruzadas aleatorias, cada estudiante califica con la misma rúbrica del taller, y la nota final es el promedio de las revisiones recibidas (el docente puede sobrescribirla). |
| Detección de similitud | `SimilitudEntrega` | **No es un motor de plagio contra internet.** Compara con `difflib` el texto de las entregas de una tarea entre sí (solo archivos de texto plano: `.txt .md .csv .py .html .js .json`); es un apoyo rápido para que el docente revise coincidencias sospechosas entre compañeros de curso. |
| Grupos del curso | `GrupoCurso`, `MiembroGrupoCurso` | Equipos de trabajo dentro de un curso, independientes del Grupo académico institucional (`academico.Grupo`, que es la sección oficial). |
| Restricciones de acceso | `RequisitoAcceso` (relación genérica vía `ContentType`) | "Ver este Tema/Recurso/Tarea/Cuestionario solo si aprobó tal Cuestionario con tal nota mínima". Se usa `GenericForeignKey` porque es la única forma correcta en 3FN de expresar una condición que puede aplicar a varias tablas distintas sin duplicar columnas de "requisito" en cada una. |
| Copia de seguridad / duplicar curso | vista `duplicar_curso` | Clona la estructura (temas, recursos, tareas, cuestionarios con preguntas/opciones, foros vacíos, glosario, rúbricas) hacia un curso nuevo en otro período. **No** copia datos de estudiantes (entregas, mensajes, asistencia, intentos) — el mismo alcance que un backup/restore de curso en Moodle usado para reutilizar contenido de un semestre a otro. |
| Videoconferencia | `PlataformaVideo`, `SesionVirtual` | **El enlace lo pega el docente** (Zoom/Meet/Teams/otro); no se aprovisiona la reunión automáticamente vía API porque eso exige credenciales OAuth propias de cada institución con cada proveedor, fuera del alcance de este proyecto. Se integra en el calendario del curso y notifica a los matriculados. |
| Exportar calendario | vista `calendario_ics` (`/aula/calendario.ics`) | Genera un `.ics` válido (eventos, tareas, cierres de cuestionarios y videollamadas) importable en Google Calendar/Outlook/Apple Calendar. |
| App móvil / notificaciones | `static/manifest.json`, `static/sw.js`, `notificaciones/views.no_leidas_json` | **No es una app nativa** (eso requeriría un proyecto iOS/Android aparte). Es una **PWA instalable**: manifest + service worker para que el navegador ofrezca "Instalar app" en escritorio/Android/iOS. Además, un sondeo cada 30s muestra notificaciones nativas del navegador (`Notification` API) sin recargar la página — funcionalmente similar a push mientras la app está abierta, aunque **no es push real** (eso exige un servicio push externo con claves VAPID, fuera del alcance sin infraestructura adicional). |

### Nuevas migraciones
- `0003_asignacionrevision_grupocurso_plataformavideo_and_more.py` — esquema de los modelos nuevos.
- `0004_seed_tipos_extra.py` — siembra los tipos de recurso "Página"/"Paquete interactivo" y el catálogo de plataformas de videoconferencia.

### Nuevas rutas (`/aula/...`)
`recurso/<id>/`, `glosario/`, `rubricas/`, `taller/<id>/`, `grupos/`,
`requisito/<modelo>/<id>/nuevo/`, `sesion-virtual/nueva/`, `duplicar/`,
`calendario.ics` — ver `aula_virtual/urls.py` para el listado completo.

### Pruebas
`scripts/test_aula_virtual_avanzado.py` cubre de punta a punta los 10
módulos de esta fase (página, SCORM/H5P, glosario, rúbricas, calificación
con rúbrica, similitud, grupos, restricciones de acceso, talleres con
revisión por pares, videoconferencia + calendario, export .ics,
notificaciones JSON y duplicar curso). Ejecutar igual que el de fase 1:

```bash
python manage.py shell < scripts/test_aula_virtual_avanzado.py
```
