-- ============================================
-- CREAR BASE DE DATOS
-- ============================================

CREATE DATABASE IF NOT EXISTS sistema_bibliotecario;

USE sistema_bibliotecario;

-- ============================================
-- TABLA: libros
-- ============================================

CREATE TABLE IF NOT EXISTS libros (
    id_libro INT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(20) NOT NULL UNIQUE,
    titulo VARCHAR(150) NOT NULL,
    autor VARCHAR(100) NOT NULL,
    cantidad INT NOT NULL DEFAULT 0,
    prestados INT NOT NULL DEFAULT 0,
    disponibles INT GENERATED ALWAYS AS (cantidad - prestados) STORED,
    devueltos INT NOT NULL DEFAULT 0,
    estado_libro BOOLEAN DEFAULT TRUE,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- ============================================
-- TABLA: prestamos
-- ============================================

CREATE TABLE IF NOT EXISTS prestamos (
    id_prestamo INT AUTO_INCREMENT PRIMARY KEY,
    id_libro INT NOT NULL,
    nombre_estudiante VARCHAR(100) NOT NULL,
    fecha_prestamo DATE NOT NULL,
    fecha_devolucion DATE NULL,
    estado ENUM('PRESTADO', 'DEVUELTO') DEFAULT 'PRESTADO',

    CONSTRAINT fk_prestamos_libros
        FOREIGN KEY (id_libro)
        REFERENCES libros(id_libro)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- ============================================
-- TABLA: estadisticas
-- ============================================

CREATE TABLE IF NOT EXISTS estadisticas (
    id_estadistica INT AUTO_INCREMENT PRIMARY KEY,
    total_libros INT DEFAULT 0,
    total_prestamos INT DEFAULT 0,
    total_devoluciones INT DEFAULT 0,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- TABLA: Login
-- ============================================

CREATE TABLE IF NOT EXISTS login (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL
);