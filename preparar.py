"""Se ejecuta al publicar: crea las tablas y el primer administrador.

El administrador se toma de las variables ADMIN_USUARIO y ADMIN_CONTRASENA.
Si ya existe un administrador, no cambia nada.
"""
import os

import crear_tablas
from db import conectar
from seguridad import cifrar_contrasena


def main():
    crear_tablas.main()
    with conectar() as conexion:
        if conexion.execute("SELECT id FROM administradores LIMIT 1").fetchone():
            print("Ya existe un administrador. No se hicieron cambios.")
            return
        usuario = os.environ.get("ADMIN_USUARIO", "").strip().lower()
        contrasena = os.environ.get("ADMIN_CONTRASENA", "")
        if not 3 <= len(usuario) <= 30 or not 10 <= len(contrasena) <= 128:
            raise SystemExit(
                "ERROR: revisa ADMIN_USUARIO (3 a 30 caracteres) y "
                "ADMIN_CONTRASENA (10 a 128 caracteres)."
            )
        conexion.execute(
            "INSERT INTO administradores (usuario, contrasena_hash) VALUES (%s, %s)",
            (usuario, cifrar_contrasena(contrasena)),
        )
    print("Listo: administrador creado.")


if __name__ == "__main__":
    main()
