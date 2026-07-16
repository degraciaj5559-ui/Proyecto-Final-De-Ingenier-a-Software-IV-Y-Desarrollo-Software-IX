-- ============================================================
-- Script SQL - LMS Universitario
-- Base de datos: MariaDB
-- José De Gracia | Desarrollo IX | UTP 2026
-- ============================================================

-- Crear la base de datos
CREATE DATABASE IF NOT EXISTS plataforma_educativa
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

-- Crear el usuario de la aplicación
CREATE USER IF NOT EXISTS 'lms_user'@'localhost' IDENTIFIED BY 'lms_password_2026';
CREATE USER IF NOT EXISTS 'lms_user'@'127.0.0.1' IDENTIFIED BY 'lms_password_2026';

-- Otorgar permisos completos sobre la base de datos
GRANT ALL PRIVILEGES ON plataforma_educativa.* TO 'lms_user'@'localhost';
GRANT ALL PRIVILEGES ON plataforma_educativa.* TO 'lms_user'@'127.0.0.1';

-- Aplicar cambios de permisos
FLUSH PRIVILEGES;

-- Usar la base de datos
USE plataforma_educativa;

-- Verificar creación
SELECT 'Base de datos plataforma_educativa creada correctamente.' AS mensaje;
SELECT 'Usuario lms_user creado y permisos otorgados.' AS mensaje;

-- ============================================================
-- SIGUIENTE PASO:
--   Después de ejecutar este script como root de MariaDB,
--   corre las migraciones de Django:
--
--       python manage.py makemigrations
--       python manage.py migrate
--
-- Las tablas serán creadas automáticamente por Django.
-- ============================================================
