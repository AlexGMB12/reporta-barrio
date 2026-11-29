"""Punto de entrada de la aplicación.

En tu computadora:   python app.py
En internet:         gunicorn app:app
"""
import os
from datetime import timedelta

import psycopg
from flask import Flask, render_template
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix

from config import (MAX_FOTO_MB, NOMBRE_SISTEMA, ZONA_ECUADOR, obtener_variable)
from db import cerrar_conexion
from rutas_admin import admin
from rutas_publicas import publico
from seguridad import token_csrf, verificar_csrf


def crear_app():
    app = Flask(__name__)
    en_internet = os.environ.get("RENDER") == "true"  # Render define esta variable

    app.config.update(
        SECRET_KEY=obtener_variable("SECRET_KEY"),
        MAX_CONTENT_LENGTH=(MAX_FOTO_MB + 1) * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=en_internet,  # en internet solo viaja por HTTPS
        PERMANENT_SESSION_LIFETIME=timedelta(hours=2),
    )
    if en_internet:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    app.before_request(verificar_csrf)
    app.teardown_appcontext(cerrar_conexion)
    app.register_blueprint(publico)
    app.register_blueprint(admin)

    app.jinja_env.globals.update(csrf_token=token_csrf, NOMBRE=NOMBRE_SISTEMA,
                                 MAX_FOTO_MB=MAX_FOTO_MB)

    @app.template_filter("fecha")
    def formato_fecha(valor):
        return valor.astimezone(ZONA_ECUADOR).strftime("%d/%m/%Y %H:%M")

    @app.after_request
    def cabeceras_seguridad(respuesta):
        respuesta.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' blob:; "
            "frame-ancestors 'none'; form-action 'self'"
        )
        respuesta.headers["X-Content-Type-Options"] = "nosniff"
        respuesta.headers["X-Frame-Options"] = "DENY"
        respuesta.headers["Referrer-Policy"] = "same-origin"
        return respuesta

    # ---------- Manejo de errores ----------
    def pagina_error(codigo, titulo, mensaje):
        return render_template("error.html", codigo=codigo, titulo=titulo,
                               mensaje=mensaje), codigo

    @app.errorhandler(HTTPException)
    def error_http(error):
        mensajes = {
            400: ("Solicitud no válida", error.description),
            404: ("Página no encontrada", "La página o el reporte que buscas no existe."),
            405: ("Acción no permitida", "Esa acción no se puede hacer desde aquí."),
            413: ("Archivo demasiado grande",
                  f"La foto no puede pesar más de {MAX_FOTO_MB} MB. Vuelve atrás y elige otra."),
        }
        titulo, mensaje = mensajes.get(error.code, ("Ocurrió un error", "Inténtalo de nuevo."))
        return pagina_error(error.code, titulo, mensaje)

    @app.errorhandler(psycopg.Error)
    def error_base_datos(error):
        app.logger.error("Error de base de datos: %s", error)
        return pagina_error(503, "Servicio no disponible",
                            "No pudimos completar la operación con la base de datos. "
                            "Inténtalo de nuevo en unos segundos.")

    @app.errorhandler(Exception)
    def error_inesperado(error):
        app.logger.exception("Error inesperado")
        return pagina_error(500, "Error interno", "Algo salió mal. Inténtalo de nuevo.")

    return app


app = crear_app()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
