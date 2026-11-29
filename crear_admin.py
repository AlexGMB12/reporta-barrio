"""Crea un administrador o cambia su contraseña. Uso:  python crear_admin.py"""
from getpass import getpass

from db import conectar
from seguridad import cifrar_contrasena


def main():
    usuario = input("Usuario administrador: ").strip().lower()
    if not 3 <= len(usuario) <= 30:
        raise SystemExit("El usuario debe tener entre 3 y 30 caracteres.")

    print("(Al escribir la contraseña no se verá nada en pantalla: es normal)")
    contrasena = getpass("Contraseña (mínimo 10 caracteres): ")
    if not 10 <= len(contrasena) <= 128:
        raise SystemExit("La contraseña debe tener entre 10 y 128 caracteres.")
    if contrasena != getpass("Repite la contraseña: "):
        raise SystemExit("Las contraseñas no coinciden. Intenta de nuevo.")

    with conectar() as conexion:
        existe = conexion.execute(
            "SELECT id FROM administradores WHERE usuario = %s", (usuario,)
        ).fetchone()
        if existe:
            respuesta = input("Ese usuario ya existe. ¿Cambiar su contraseña? (s/n): ")
            if respuesta.strip().lower() != "s":
                raise SystemExit("No se hizo ningún cambio.")
            conexion.execute(
                "UPDATE administradores SET contrasena_hash = %s WHERE id = %s",
                (cifrar_contrasena(contrasena), existe["id"]),
            )
        else:
            conexion.execute(
                "INSERT INTO administradores (usuario, contrasena_hash) VALUES (%s, %s)",
                (usuario, cifrar_contrasena(contrasena)),
            )
        conexion.execute("DELETE FROM intentos_login")
    print(f"Listo: el administrador '{usuario}' ya puede iniciar sesión.")


if __name__ == "__main__":
    main()
