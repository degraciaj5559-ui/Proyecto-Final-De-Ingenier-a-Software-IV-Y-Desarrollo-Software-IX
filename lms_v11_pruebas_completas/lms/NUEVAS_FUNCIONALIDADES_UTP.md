# Comportamiento real de matrícula UTP — Cita, carrito, recargo, pago y becas

Este documento resume la nueva capa de funcionalidades agregada para que el
sistema imite el comportamiento operativo real de la matrícula de la UTP
(no solo la estructura genérica de un sistema de matrícula), manteniendo la
base de datos en **3FN**. Todo se implementó como tablas nuevas o campos
agregados a tablas ya existentes; no se reestructuró nada de lo ya
construido.

## Nueva app `matricula_utp`

Contiene todo lo específico de este comportamiento, relacionado con
`usuarios.Usuario` y `cursos.PeriodoAcademico` sin duplicar nada:

- **`CitaMatricula`** — cita de matrícula individual por estudiante y
  período (fecha/hora propia, no matrícula masiva simultánea). Se genera
  automáticamente con `services.generar_citas_matricula()`, dando cita más
  temprana a quien tiene más créditos aprobados (imita el criterio real de
  citar primero a los años superiores). Acción de administrador:
  **Generar Citas de Matrícula**.
- **`TipoBeca` / `Beca`** — catálogo de tipos de beca (excelencia,
  deportiva, necesidad económica, trabajador, completa) y las becas
  otorgadas por período, con documento de respaldo y aprobación de un
  administrador.
- **`MetodoPago` / `EstadoPago` / `Pago`** — pago de la matrícula del
  período (tarjeta, banco, billetera electrónica o efectivo), con el
  desglose de monto base, recargo por mora y descuento de beca.

## Cambios en tablas existentes (sin romper nada)

- **`cursos.PeriodoAcademico`**: se agregaron `fecha_inicio_matricula`,
  `fecha_fin_matricula`, `dias_recargo_50`, `dias_recargo_100` y `cerrado`
  (cierre de período: bloquea editar Calificación/Matrícula).
- **`cursos.Matricula`**: se agregó el catálogo `EstadoMatricula`
  (`carrito` → `confirmada` → `retirada`) más `fecha_confirmacion`,
  `fecha_retiro` y `motivo_retiro` (voluntario vs. baja justificada/médica).
  El campo `activa` se mantiene por compatibilidad.
- **`usuarios.Usuario`**: se agregó `carrera` (FK a `academico.Carrera`) y
  `codigo_estudiante`. Esto da un listado de estudiantes **ya establecido**
  por carrera/facultad —la carrera oficial del estudiante—, independiente
  de en qué cursos se matricule ese período.

## Reglas de negocio (`matricula_utp/services.py`)

- **`calcular_recargo(periodo, fecha)`** — 0% dentro de la ventana; 50% los
  primeros `dias_recargo_50` días después del fin de matrícula; 100% hasta
  `dias_recargo_100` días; después de eso ya no se permite matricular por
  mora (`None`).
- **`hay_choque_horario(estudiante, curso)`** — compara `HorarioDia` del
  curso nuevo contra todo lo que el estudiante ya tiene en el carrito o
  confirmado, día por día y hora por hora.
- **`validar_prerrequisitos(estudiante, curso)`** — usa
  `Asignatura.prerequisitos` (ya existente) para bloquear cursos sin el
  prerrequisito aprobado.
- **`en_ventana_de_cita_o_general`** — permite matricular si ya llegó la
  cita individual del estudiante o si ya abrió la matrícula general.

## Flujo de pantallas

1. **Mi Cita de Matrícula** (`/matricula/cita/`) — el estudiante ve su
   fecha/hora asignada.
2. **Armar Horario** (`/matricula/horario/`) — carrito: agrega cursos por
   grupo; valida cupo, prerrequisitos y choques antes de dejarlo agregar.
3. **Confirmar Matrícula** (`/matricula/confirmar/`) — muestra el monto
   base, el recargo por mora (si aplica) y el descuento de una beca activa;
   al pagar, el pago queda registrado y las matrículas pasan a
   `confirmada`.
4. **Mis Pagos** (`/matricula/pagos/`) — historial de pagos del estudiante.
5. **Becas** (`/matricula/becas/`) — listado (docente/administrador) y
   formulario para otorgar becas (administrador).
6. **Estudiantes por Facultad/Carrera** (`/matricula/estudiantes/`) —
   listado con visibilidad por rol: administrador ve todo, docente solo
   ve las carreras de los cursos que imparte, estudiante no tiene acceso.

## Migraciones

Las migraciones se generaron y se probaron corriéndolas de punta a punta
(incluyendo las migraciones de datos reales de la UTP que ya traía el
proyecto) para evitar el error clásico de agregar una FK con `default` a
una tabla catálogo que todavía no tiene esa fila:

- `cursos/migrations/0003_...` crea el catálogo `EstadoMatricula` y los
  demás campos nuevos (sin la FK `estado` todavía).
- `cursos/migrations/0004_seed_estados_matricula.py` siembra
  `carrito` / `confirmada` / `retirada`.
- `cursos/migrations/0005_matricula_estado.py` agrega la FK `estado` a
  `Matricula` (ya con el catálogo poblado).
- `cursos/migrations/0006_backfill_estado_matricula.py` marca las
  matrículas reales que ya existían como `confirmada` o `retirada` según
  su valor de `activa`, en vez de dejarlas todas en `carrito`.
- `matricula_utp/migrations/0001_initial.py` + `0002_seed_catalogos.py`
  crean y siembran los catálogos nuevos (`MetodoPago`, `EstadoPago`,
  `TipoBeca`).
