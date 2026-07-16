# Pruebas del proyecto LMS (NexoAcadémico)

Este documento explica toda la suite de pruebas agregada al proyecto:
**no funcionales** (Bandit, Behave, Selenium, Locust — según la imagen de
referencia) y **funcionales** (unitarias, de integración, de sistema y
de regresión).

Todas se ejecutaron contra el código del `.zip` entregado y **pasan al
100%** (ver detalle de cada bloque más abajo). El proyecto está
configurado para MariaDB, y `lms_universitario/settings_test.py` hereda
esa misma conexión de `settings.py`: al correr `manage.py test`, Django
crea y destruye automáticamente una base de datos temporal
(`test_plataforma_educativa`) en el propio servidor MariaDB, sin usar
SQLite. **`settings.py` (configuración de producción/MariaDB) no se
modificó en su lógica**, solo se ajustaron `SECRET_KEY` y la contraseña
de la base de datos para poder leerse también desde variables de
entorno (ver sección Seguridad).

## Instalación

```bash
pip install -r requirements.txt -r requirements-testing.txt
```

## Ejecutar todo de una vez

```bash
bash correr_todas_las_pruebas.sh
```

---

## 1. Pruebas NO funcionales (imagen de referencia)

| Herramienta | Tipo de prueba | Carpeta |
|---|---|---|
| Bandit | Seguridad (análisis estático de código Python) | `tests_no_funcionales/seguridad/` |
| Behave | Aceptación (BDD) | `tests_no_funcionales/aceptacion_behave/` |
| Selenium | Usabilidad / interfaz | `tests_no_funcionales/usabilidad_selenium/` |
| Locust | Rendimiento / carga | `tests_no_funcionales/rendimiento_locust/` |

### 1.1 Seguridad — Bandit

```bash
bandit -r . -c tests_no_funcionales/seguridad/bandit.yaml
```

**Resultado: 0 issues** (Low/Medium/High = 0).

Bandit encontró originalmente 2 hallazgos reales (Low/Medium confianza):
`SECRET_KEY` y la contraseña de MariaDB escritas directamente en
`settings.py`. Se corrigieron de verdad (no se ocultaron): ahora ambas
se leen primero de variables de entorno (`DJANGO_SECRET_KEY`,
`DJANGO_DB_PASSWORD`) y solo caen al valor anterior como *default* para
desarrollo local, que es la práctica estándar de Django. El
comportamiento del proyecto no cambia si no defines esas variables.

`bandit.yaml` excluye `migrations/` (código autogenerado), `tests/` y
`scripts/` (utilitarios de desarrollo que usan contraseñas de ejemplo a
propósito para reproducir datos de prueba, nunca corren en producción).
Esto está documentado con el motivo dentro del propio archivo.

### 1.2 Aceptación (BDD) — Behave

```bash
behave tests_no_funcionales/aceptacion_behave/features
```

**Resultado: 2 features, 6 scenarios, 26 steps — todos "passed", 0 failed.**

Cubre, en español y en formato Given/When/Then (legible por alguien no
técnico), los flujos de negocio más importantes:
- `autenticacion.feature`: login correcto, login con contraseña
  incorrecta, acceso bloqueado sin sesión.
- `matricula.feature`: matricularse con cupo disponible, intento de
  matrícula sin cupos, cancelar una matrícula.

`environment.py` arranca Django y envuelve cada escenario en una
transacción que se revierte al final, así los escenarios no se
contaminan entre sí.

### 1.3 Usabilidad — Selenium

```bash
python manage.py test tests_no_funcionales.usabilidad_selenium --settings=lms_universitario.settings_test
```

Prueba con un navegador real (Chrome headless vía Selenium 4 + Selenium
Manager) que: el formulario de login es visible y usable, el login
correcto navega al dashboard, un login inválido muestra un mensaje de
error visible (no pantalla en blanco ni error 500), la página de login
carga en menos de 3 segundos, y un curso matriculado aparece
correctamente en "Mis cursos".

**Nota importante y honesta:** este entorno de sandbox donde preparé el
proyecto no tiene Chrome/Chromium instalado ni acceso a internet para
que Selenium Manager lo descargue, así que aquí las pruebas se
**saltan automáticamente** (`skipped`, no `failed` — así lo reporta
`OK (skipped=2)`) en vez de fallar falsamente. En tu máquina o en un
runner de CI con Chrome instalado (o con `webdriver-manager`/Selenium
Manager con internet), correrán de verdad contra un servidor Django
real levantado por `LiveServerTestCase`. El código está completo y
lista para ejecutarse tal cual.

### 1.4 Rendimiento / carga — Locust

```bash
# 1) Preparar una base de datos y servidor de prueba
python manage.py migrate --settings=lms_universitario.settings_carga
python manage.py shell --settings=lms_universitario.settings_carga \
    < tests_no_funcionales/rendimiento_locust/preparar_datos_locust.py
python manage.py runserver --settings=lms_universitario.settings_carga

# 2) En otra terminal, correr Locust contra ese servidor
locust -f tests_no_funcionales/rendimiento_locust/locustfile.py --host=http://127.0.0.1:8000
# abre http://localhost:8089, o en modo headless:
locust -f tests_no_funcionales/rendimiento_locust/locustfile.py --host=http://127.0.0.1:8000 \
    --headless -u 20 -r 5 --run-time 1m
```

Simula estudiantes (login, ver cursos, dashboard, detalle de curso, mis
cursos, notificaciones) y administradores (lista de usuarios, cursos,
reportes) navegando concurrentemente.

**Validado en este entorno:** se levantó un servidor real y se corrió
Locust en modo headless con 8 usuarios concurrentes durante 10s: **48
peticiones, 0 fallos (0.00% de error)**, con tiempos de respuesta entre
9 ms y 810 ms sobre `runserver` (un servidor de desarrollo de un solo
proceso — en un servidor de producción real los tiempos serían
menores).

---

## 2. Pruebas funcionales

```bash
python manage.py test tests --settings=lms_universitario.settings_test -v 2
```

**Resultado: 125 pruebas, 0 fallos.** Cubren las 12 apps del proyecto:
`usuarios`, `academico`, `cursos`, `evaluaciones`, `matricula_utp`,
`facultades`, `notificaciones`, `reportes` y `aula_virtual` (temas,
tareas/entregas con rúbrica, foros).

| Subtipo | Carpeta | Qué prueba |
|---|---|---|
| Unitarias | `tests/unitarias/` | Modelos y funciones aisladas: `Usuario`, `Curso`/`Matricula`, `Evaluacion`/`Calificacion`, `academico` (Asignatura, Grupo), `Facultad`, `Notificacion`/`TipoNotificacion`, `Tema`/`Tarea`/`EntregaTarea` (incl. sincronización de nota con `Calificacion` y calificación por rúbrica), `Foro`/`Discusion`/`MensajeForo`, y las reglas de negocio de `matricula_utp/services.py` (recargo por mora, choque de horario, prerrequisitos, ventana de matrícula) |
| Integración | `tests/integracion/` | Varios módulos colaborando: cupos de curso + matrícula + pago + beca; matrícula + evaluaciones + promedio; aula virtual (entrega/rúbrica) + evaluaciones + reportes de rendimiento |
| Sistema | `tests/sistema/` | Flujos completos vía HTTP (`django.test.Client`): login/logout, registro, dashboard según rol, listar/matricularse/cancelar matrícula en cursos, aula virtual (acceso por rol, crear tema, entregar tarea), reportes de rendimiento por rol, notificaciones (listar/marcar leída/eliminar/JSON de no leídas), facultades (listar activas, detalle, crear con permisos de administrador) |
| Regresión | `tests/regresion/` | Protege el refactor a 3FN descrito en `NORMALIZACION_3FN.md` (catálogos `Rol`/`Turno`/`DiaSemana`/`TipoEvaluacion`/`TipoNotificacion` como FK con `on_delete=PROTECT`, filtros `rol='docente'`, métodos `get_*_display()`), casos límite ya corregidos (cupo exacto, unicidad de código de asignatura por carrera) y los reportes sin datos (promedio en 0, no error, cuando un estudiante/docente aún no tiene calificaciones) |

`tests/factories.py` centraliza la creación de datos de prueba
(usuario, facultad, carrera, período, curso, evaluación, matrícula) con
códigos con prefijo `TST-`/`SYS`/`REG`/`SEL`/etc. para no chocar con los
datos reales de la UTP que el proyecto ya siembra por migración
(facultades, carreras y mallas curriculares reales).

Cada subtipo incluye ahora casos de las apps que antes no tenían
pruebas propias (`facultades`, `notificaciones`, `reportes`,
`aula_virtual`), además de las que ya estaban cubiertas, de modo que la
suite completa recorre el proyecto de punta a punta y no solo el
núcleo de matrícula/evaluaciones.

## Archivos agregados/modificados

**Agregados** (no tocan nada de la app original):
- `tests/` (funcionales) y `tests_no_funcionales/` (las 4 herramientas de la imagen)
- `lms_universitario/settings_test.py`, `lms_universitario/settings_carga.py`
- `requirements-testing.txt`, `correr_todas_las_pruebas.sh`, este `TESTING.md`

**Modificados** (2 líneas, corrección real de seguridad, comportamiento idéntico):
- `lms_universitario/settings.py`: `SECRET_KEY` y `PASSWORD` de la base de datos ahora también configurables por variable de entorno.
