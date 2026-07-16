#!/bin/bash
# ============================================================
# Script de configuración - LMS Universitario (MariaDB)
# José De Gracia - Desarrollo IX - UTP 2026
# ============================================================

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║   LMS Universitario - MariaDB Setup          ║"
echo "║   José De Gracia | Desarrollo IX | UTP       ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

# 0. Crear base de datos en MariaDB
echo "[0/6] Configurando base de datos en MariaDB..."
echo "  → Ejecuta el siguiente comando como root de MariaDB:"
echo "     mariadb -u root -p < scripts/crear_bd.sql"
echo ""
read -p "  ¿Ya ejecutaste el script SQL? (s/n): " bd_lista
if [ "$bd_lista" != "s" ] && [ "$bd_lista" != "S" ]; then
    echo "  Por favor ejecuta primero: mariadb -u root -p < scripts/crear_bd.sql"
    exit 1
fi

# 1. Crear entorno virtual
echo "[1/6] Creando entorno virtual..."
python -m venv venv
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null

# 2. Instalar dependencias del sistema (para mysqlclient)
echo "[2/6] Verificando dependencias del sistema..."
if command -v apt-get &> /dev/null; then
    echo "  → Instalando libmariadb-dev (requiere sudo)..."
    sudo apt-get install -y libmariadb-dev pkg-config python3-dev 2>/dev/null || true
elif command -v yum &> /dev/null; then
    echo "  → Instalando MariaDB-devel (requiere sudo)..."
    sudo yum install -y MariaDB-devel python3-devel 2>/dev/null || true
fi

# 3. Instalar dependencias Python
echo "[3/6] Instalando dependencias Python..."
pip install -r requirements.txt

# 4. Migraciones
echo "[4/6] Aplicando migraciones..."
python manage.py makemigrations
python manage.py migrate

# 5. Superusuario
echo ""
echo "[5/6] Crear superusuario administrador:"
python manage.py createsuperuser

# 6. Datos de prueba
echo ""
echo "[6/6] ¿Cargar datos de prueba? (s/n)"
read -p "  → " cargar
if [ "$cargar" = "s" ] || [ "$cargar" = "S" ]; then
    python manage.py shell < scripts/cargar_datos_prueba.py
    echo "  ✓ Datos de prueba cargados."
fi

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║  ✓ Listo. LMS conectado a MariaDB            ║"
echo "║  Ejecuta: python manage.py runserver         ║"
echo "║  Accede:  http://127.0.0.1:8000              ║"
echo "╚══════════════════════════════════════════════╝"
echo ""
