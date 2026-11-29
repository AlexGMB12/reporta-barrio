"""Crea las tablas en Neon. Uso:  python crear_tablas.py"""
from pathlib import Path

from db import conectar


def main():
    sql = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    # Quitamos los comentarios y ejecutamos las instrucciones una por una.
    lineas = [linea.split("--")[0] for linea in sql.splitlines()]
    instrucciones = [i.strip() for i in "\n".join(lineas).split(";") if i.strip()]

    with conectar() as conexion:
        for instruccion in instrucciones:
            conexion.execute(instruccion)
    print("Listo: las tablas están creadas en la base de datos.")


if __name__ == "__main__":
    main()
