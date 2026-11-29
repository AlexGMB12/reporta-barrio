-- Tablas del sistema. Se pueden ejecutar varias veces sin borrar datos.

CREATE TABLE IF NOT EXISTS administradores (
    id              SERIAL PRIMARY KEY,
    usuario         VARCHAR(30)  NOT NULL UNIQUE,
    contrasena_hash TEXT         NOT NULL,  -- nunca se guarda la contraseña real
    creado_en       TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reportes (
    id             SERIAL PRIMARY KEY,
    codigo         VARCHAR(12)   NOT NULL UNIQUE,
    tipo           VARCHAR(60)   NOT NULL,
    descripcion    VARCHAR(1000) NOT NULL,
    ubicacion      VARCHAR(200)  NOT NULL,
    estado         VARCHAR(20)   NOT NULL DEFAULT 'Pendiente'
                   CHECK (estado IN ('Pendiente', 'En proceso', 'Atendido')),
    creado_en      TIMESTAMPTZ   NOT NULL DEFAULT NOW(),
    actualizado_en TIMESTAMPTZ   NOT NULL DEFAULT NOW()
);

-- Las fotos van en una tabla aparte para que las listas carguen rápido.
CREATE TABLE IF NOT EXISTS fotos (
    reporte_id INTEGER PRIMARY KEY REFERENCES reportes(id) ON DELETE CASCADE,
    imagen     BYTEA   NOT NULL
);

-- Historial: cada cambio de estado y la nota que ve el ciudadano.
CREATE TABLE IF NOT EXISTS historial (
    id         SERIAL PRIMARY KEY,
    reporte_id INTEGER      NOT NULL REFERENCES reportes(id) ON DELETE CASCADE,
    estado     VARCHAR(20)  NOT NULL,
    nota       VARCHAR(300) NOT NULL DEFAULT '',
    fecha      TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- Control de intentos fallidos de inicio de sesión.
CREATE TABLE IF NOT EXISTS intentos_login (
    id    SERIAL PRIMARY KEY,
    clave VARCHAR(120) NOT NULL,
    fecha TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);
