"""Configuración general del sistema.

Los datos privados se leen de variables de entorno (archivo .env en tu
computadora, o el panel del servicio de hosting cuando está en internet).
"""
import os
from datetime import timedelta, timezone

from dotenv import load_dotenv

load_dotenv()

# Puedes cambiar el nombre del sistema aquí y se actualizará en toda la web.
NOMBRE_SISTEMA = "Reporta Barrio"

TIPOS_PROBLEMA = [
    "Bache en la calle",
    "Calle dañada o deteriorada",
    "Alumbrado público",
    "Acumulación de basura",
    "Fuga de agua",
    "Otro problema de servicios públicos",
]

ESTADOS = ["Pendiente", "En proceso", "Atendido"]

# Hora de Ecuador continental (UTC-5, sin horario de verano)
ZONA_ECUADOR = timezone(timedelta(hours=-5))

MAX_FOTO_MB = 5
REPORTES_POR_PAGINA = 10


def obtener_variable(nombre):
    """Devuelve una variable de entorno obligatoria o explica qué falta."""
    valor = os.environ.get(nombre, "").strip()
    if not valor:
        raise RuntimeError(
            f"Falta la variable de entorno {nombre}. "
            "Revisa tu archivo .env (usa .env.example como guía)."
        )
    return valor
