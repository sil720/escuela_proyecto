-- Crear base de datos
CREATE DATABASE evaluacion;

-- Conectarse a la base
\c evaluacion;

-- Crear rol administrador con contraseña por defecto
CREATE ROLE admin LOGIN PASSWORD 'escuela525';
GRANT ALL PRIVILEGES ON DATABASE evaluacion TO admin;

-- Crear tabla principal con campos de auditoría
CREATE TABLE ficha_visual (
    id SERIAL PRIMARY KEY,
    establecimiento VARCHAR(200),
    alumno_nombre VARCHAR(100) NOT NULL,
    alumno_apellido VARCHAR(100) NOT NULL,
    turno VARCHAR(50),
    docente_nombre VARCHAR(100),
    docente_apellido VARCHAR(100),
    sexo CHAR(1) CHECK (sexo IN ('F','M')),
    dni VARCHAR(20) UNIQUE,  -- DNI único para evitar duplicados
    sala VARCHAR(100),
    fecha_nacimiento DATE,
    fecha DATE,
    obra_social VARCHAR(200),
    evaluador VARCHAR(200),
    od_lejos VARCHAR(50),
    oi_lejos VARCHAR(50),
    ambos_cerca VARCHAR(50),
    estado_ojos VARCHAR(20) CHECK (estado_ojos IN ('Alterada','Dudosa','Conservada')),
    apreciacion VARCHAR(20) CHECK (apreciacion IN ('GRADO I','GRADO II','GRADO III')),
    autoriza BOOLEAN,
    observaciones TEXT,
    aprobado BOOLEAN DEFAULT FALSE,   -- Solo el admin puede cambiar a TRUE
    fue_oftalmologo BOOLEAN DEFAULT FALSE, -- Para estadísticas
    en_tratamiento BOOLEAN DEFAULT FALSE,  -- Nuevo campo: si está en tratamiento
    creado_por TEXT,                        -- quién lo registró
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- cuándo se registró
    modificado_por TEXT,                    -- quién lo modificó
    fecha_modificacion TIMESTAMP            -- cuándo se modificó
);

-- Permisos para admin sobre la tabla
GRANT ALL PRIVILEGES ON ficha_visual TO admin;

--------------------------------------------------------
-- FUNCIONES PARA ADMIN
--------------------------------------------------------

CREATE OR REPLACE FUNCTION crear_evaluador(nombre TEXT, clave TEXT)
RETURNS void AS $$
BEGIN
    EXECUTE format('CREATE ROLE %I LOGIN PASSWORD %L', nombre, clave);
    EXECUTE format('GRANT SELECT, INSERT, UPDATE ON ficha_visual TO %I', nombre);
    EXECUTE format('REVOKE DELETE ON ficha_visual FROM %I', nombre);
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION eliminar_evaluador(nombre TEXT)
RETURNS void AS $$
BEGIN
    EXECUTE format('DROP ROLE %I', nombre);
END;
$$ LANGUAGE plpgsql;

--------------------------------------------------------
-- TRIGGERS PARA AUDITORÍA
--------------------------------------------------------

CREATE OR REPLACE FUNCTION registrar_creacion()
RETURNS TRIGGER AS $$
BEGIN
    NEW.creado_por := current_user;
    NEW.fecha_creacion := CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_creacion
BEFORE INSERT ON ficha_visual
FOR EACH ROW
EXECUTE FUNCTION registrar_creacion();

CREATE OR REPLACE FUNCTION registrar_modificacion()
RETURNS TRIGGER AS $$
BEGIN
    NEW.modificado_por := current_user;
    NEW.fecha_modificacion := CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_modificacion
BEFORE UPDATE ON ficha_visual
FOR EACH ROW
EXECUTE FUNCTION registrar_modificacion();

--------------------------------------------------------
-- FUNCIONES PARA ESTADÍSTICAS
--------------------------------------------------------

CREATE OR REPLACE FUNCTION mar()
RETURNS TABLE(fueron INT, no_fueron INT, en_tratamiento INT, no_tratamiento INT) AS $$
BEGIN
    RETURN QUERY
    SELECT
        COUNT(*) FILTER (WHERE fue_oftalmologo = TRUE) AS fueron,
        COUNT(*) FILTER (WHERE fue_oftalmologo = FALSE) AS no_fueron,
        COUNT(*) FILTER (WHERE fue_oftalmologo = TRUE AND en_tratamiento = TRUE) AS en_tratamiento,
        COUNT(*) FILTER (WHERE fue_oftalmologo = TRUE AND en_tratamiento = FALSE) AS no_tratamiento
    FROM ficha_visual;
END;
$$ LANGUAGE plpgsql;

--------------------------------------------------------
-- FUNCIÓN PARA NECESIDAD DE IR AL OFTALMÓLOGO
--------------------------------------------------------

CREATE OR REPLACE FUNCTION necesita_oftalmologo(id_alumno INT)
RETURNS BOOLEAN AS $$
DECLARE
    estado TEXT;
BEGIN
    SELECT estado_ojos INTO estado FROM ficha_visual WHERE id = id_alumno;
    IF estado = 'Alterada' OR estado = 'Dudosa' THEN
        RETURN TRUE;
    ELSE
        RETURN FALSE;
    END IF;
END;
$$ LANGUAGE plpgsql;

--------------------------------------------------------
-- ÍNDICES PARA BÚSQUEDA RÁPIDA
--------------------------------------------------------

CREATE INDEX idx_ficha_visual_dni ON ficha_visual(dni);
CREATE INDEX idx_ficha_visual_alumno_nombre ON ficha_visual(alumno_nombre);
CREATE INDEX idx_ficha_visual_alumno_apellido ON ficha_visual(alumno_apellido);

--------------------------------------------------------
-- FUNCIÓN COMBINADA PARA OBTENER INFORMACIÓN COMPLETA
--------------------------------------------------------

CREATE OR REPLACE FUNCTION obtener_alumno_completo(dni_busqueda TEXT)
RETURNS TABLE(
    existe BOOLEAN,
    id INT,
    alumno_nombre TEXT,
    alumno_apellido TEXT,
    dni TEXT,
    estado_ojos TEXT,
    fue_oftalmologo BOOLEAN,
    en_tratamiento BOOLEAN,
    creado_por TEXT,
    fecha_creacion TIMESTAMP,
    modificado_por TEXT,
    fecha_modificacion TIMESTAMP,
    necesita_oftalmologo BOOLEAN
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        TRUE,
        id,
        alumno_nombre,
        alumno_apellido,
        dni,
        estado_ojos,
        fue_oftalmologo,
        en_tratamiento,
        creado_por,
        fecha_creacion,
        CASE WHEN fecha_modificacion IS NULL THEN NULL ELSE modificado_por END,
        CASE WHEN fecha_modificacion IS NULL THEN NULL ELSE fecha_modificacion END,
        CASE WHEN estado_ojos IN ('Alterada','Dudosa') THEN TRUE ELSE FALSE END
    FROM ficha_visual
    WHERE dni = dni_busqueda;

    IF NOT FOUND THEN
        RAISE NOTICE 'El alumno con DNI % no está registrado en la base de datos.', dni_busqueda;
        RETURN QUERY SELECT FALSE, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL;
    END IF;
END;
$$ LANGUAGE plpgsql;
