#!/usr/bin/env bash
# Ejecuta TODA la suite de pruebas del proyecto (funcionales + no
# funcionales) y muestra un resumen al final.
#
# Uso:
#   bash correr_todas_las_pruebas.sh
#
# Requiere tener instaladas las dependencias de requirements.txt y
# requirements-testing.txt (ver ese archivo).
set -uo pipefail
cd "$(dirname "$0")"

verde='\033[0;32m'
rojo='\033[0;31m'
reset='\033[0m'
fallos=0

seccion () { echo -e "\n\033[1;34m==> $1\033[0m"; }

# ── 1. Pruebas funcionales: unitarias + integración + sistema + regresión ──
seccion "PRUEBAS FUNCIONALES (unitarias, integración, sistema, regresión)"
python manage.py test tests --settings=lms_universitario.settings_test -v 2
if [ $? -ne 0 ]; then fallos=$((fallos+1)); echo -e "${rojo}✗ Pruebas funcionales FALLARON${reset}"; else echo -e "${verde}✓ Pruebas funcionales OK${reset}"; fi

# ── 2. No funcionales: seguridad (Bandit) ──
seccion "PRUEBA NO FUNCIONAL: SEGURIDAD (Bandit)"
bandit -r . -c tests_no_funcionales/seguridad/bandit.yaml
if [ $? -ne 0 ]; then fallos=$((fallos+1)); echo -e "${rojo}✗ Bandit encontró issues${reset}"; else echo -e "${verde}✓ Bandit sin issues${reset}"; fi

# ── 3. No funcionales: aceptación BDD (Behave) ──
seccion "PRUEBA NO FUNCIONAL: ACEPTACIÓN / BDD (Behave)"
behave tests_no_funcionales/aceptacion_behave/features
if [ $? -ne 0 ]; then fallos=$((fallos+1)); echo -e "${rojo}✗ Escenarios Behave fallaron${reset}"; else echo -e "${verde}✓ Escenarios Behave OK${reset}"; fi

# ── 4. No funcionales: usabilidad (Selenium) ──
seccion "PRUEBA NO FUNCIONAL: USABILIDAD (Selenium)"
python manage.py test tests_no_funcionales.usabilidad_selenium --settings=lms_universitario.settings_test -v 2
if [ $? -ne 0 ]; then fallos=$((fallos+1)); echo -e "${rojo}✗ Pruebas Selenium fallaron${reset}"; else echo -e "${verde}✓ Pruebas Selenium OK (o saltadas si no hay navegador)${reset}"; fi

seccion "RENDIMIENTO / CARGA (Locust)"
echo "Locust necesita un servidor corriendo aparte; no se ejecuta automáticamente."
echo "Ver instrucciones en tests_no_funcionales/rendimiento_locust/locustfile.py"

echo -e "\n============================================"
if [ $fallos -eq 0 ]; then
  echo -e "${verde}TODO OK: 0 secciones con fallos${reset}"
else
  echo -e "${rojo}$fallos sección(es) con fallos${reset}"
fi
exit $fallos
