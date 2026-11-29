"""Conexión con la base de datos PostgreSQL de Neon."""
import psycopg
from flask import g
from psycopg.rows import dict_row

from config import obtener_variable


def conectar():
    """Abre una conexión nueva con Neon."""
    return psycopg.connect(
        obtener_variable("DATABASE_URL"),
        row_factory=dict_row,    # cada fila llega como diccionario
        connect_timeout=15,      # Neon puede tardar un poco en "despertar"
        prepare_threshold=None,  # compatible con la conexión "pooled" de Neon
    )


def obtener_conexion():
    """Reutiliza una sola conexión durante cada visita a la página."""
    if "conexion" not in g:
        g.conexion = conectar()
    return g.conexion


def cerrar_conexion(error=None):
    """Al terminar la visita, cierra la conexión.

    Lo que no se haya confirmado con commit() se descarta automáticamente.
    """
    conexion = g.pop("conexion", None)
    if conexion is not None:
        conexion.close()
